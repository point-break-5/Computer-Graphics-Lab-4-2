import math
import os

# Select the Linux OpenGL backend before importing PyOpenGL.
os.environ["PYOPENGL_PLATFORM"] = "glx"

from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT,
    GL_MODELVIEW,
    GL_POINTS,
    GL_PROJECTION,
    glBegin,
    glClear,
    glClearColor,
    glColor3f,
    glEnd,
    glLoadIdentity,
    glMatrixMode,
    glPointSize,
    glVertex2i,
    glViewport,
    glWindowPos2i,
)
from OpenGL.GLU import gluOrtho2D
from OpenGL.GLUT import (
    GLUT_BITMAP_8_BY_13,
    GLUT_DOUBLE,
    GLUT_RGB,
    GLUT_WINDOW_HEIGHT,
    GLUT_WINDOW_WIDTH,
    glutBitmapCharacter,
    glutCreateWindow,
    glutDisplayFunc,
    glutGet,
    glutInit,
    glutInitDisplayMode,
    glutInitWindowSize,
    glutMainLoop,
    glutPostRedisplay,
    glutReshapeFunc,
    glutSwapBuffers,
    glutTimerFunc,
)

WIDTH, HEIGHT = 960, 540
WINDOW_TITLE = b"Lab 09 - 30 Nov 26"
RIGHT_WHEEL_CENTER = (180, 135)
LEFT_WHEEL_CENTER = (-180, 135)
OUTER_RADIUS = 80
INNER_RADIUS = 20
SPOKE_COUNT = 5
FRAME_DELAY_MS = 16
CENTER_COLOR = (0.45, 0.90, 1.0)
theta = 0


def reshape(width, height):
    # Keep the same centered drawing coordinates when the window resizes.
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-WIDTH // 2, WIDTH // 2 - 1, -HEIGHT // 2, HEIGHT // 2 - 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def circle_points(radius):
    # Bresenham computes one octant. Reflection supplies the other seven.
    points = []
    x, y = radius, 0
    decision = 3 - 2 * radius
    while y <= x:
        points.extend([
            (x, y), (y, x), (-y, x), (-x, y),
            (-x, -y), (-y, -x), (y, -x), (x, -y),
        ])

        if decision < 0:
            decision += 4 * y + 6
        else:
            decision += 4 * (y - x) + 10
            x -= 1
        y += 1
    return points


def bresenham_points(x0, y0, x1, y1):
    points = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    # The signs tell us which way to step toward the endpoint.
    step_x = 1
    step_y = 1
    if x0 > x1:
        step_x = -1
    if y0 > y1:
        step_y = -1
    decision = dx - dy

    while True:
        points.append((x0, y0))
        if (x0, y0) == (x1, y1):
            break

        # Test both directions against the same error before taking either step.
        twice_decision = 2 * decision
        if twice_decision > -dy:
            decision -= dy
            x0 += step_x
        if twice_decision < dx:
            decision += dx
            y0 += step_y
    return points


def pixel_round(value):
    # int() truncates toward zero, so use the sign to choose the adjustment.
    if value < 0:
        return int(value - 0.5)
    return int(value + 0.5)


def make_wheel_points():
    # Store the original pixels relative to the center of the wheel.
    points = circle_points(OUTER_RADIUS)
    points.extend(circle_points(INNER_RADIUS))

    # Use the same angle at both radii so each spoke runs straight outward.
    degrees_between_spokes = 360 / SPOKE_COUNT
    for spoke in range(SPOKE_COUNT):
        angle = math.radians(spoke * degrees_between_spokes)
        direction_x = math.cos(angle)
        direction_y = math.sin(angle)
        inner_x = pixel_round(INNER_RADIUS * direction_x)
        inner_y = pixel_round(INNER_RADIUS * direction_y)
        outer_x = pixel_round(OUTER_RADIUS * direction_x)
        outer_y = pixel_round(OUTER_RADIUS * direction_y)
        spoke_points = bresenham_points(inner_x, inner_y, outer_x, outer_y)
        points.extend(spoke_points)
    return points


# Both wheels have the same shape. Save their local offsets once.
wheel_points = make_wheel_points()
horizontal_axis = bresenham_points(-WIDTH // 2, 0, WIDTH // 2 - 1, 0)
vertical_axis = bresenham_points(0, -HEIGHT // 2, 0, HEIGHT // 2 - 1)


def draw_rotated_wheel(center, points, angle):
    xc, yc = center
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)

    # T(xc, yc) * R(angle) * T(-xc, -yc).
    # The last column combines the two translations around the rotation.
    translate_x = xc * (1 - cosine) + yc * sine
    translate_y = yc * (1 - cosine) - xc * sine
    pivot_matrix = (
        (cosine, -sine, translate_x),
        (sine, cosine, translate_y),
        (0, 0, 1),
    )
    x_row, y_row, _ = pivot_matrix

    for offset_x, offset_y in points:
        # Convert the stored offset to the original canvas position.
        x = xc + offset_x
        y = yc + offset_y

        # Multiply by the column (x, y, 1). The last row keeps w equal to 1.
        rotated_x = x_row[0] * x + x_row[1] * y + x_row[2]
        rotated_y = y_row[0] * x + y_row[1] * y + y_row[2]
        glVertex2i(pixel_round(rotated_x), pixel_round(rotated_y))


def draw_wheel_info(center, angle, quadrant, direction, width, height):
    xc, yc = center
    # Anchor the text below the rim and center each row in screen pixels.
    screen_x = pixel_round((xc + WIDTH // 2) * width / (WIDTH - 1))
    baseline = pixel_round((yc - OUTER_RADIUS + HEIGHT // 2) * height / (HEIGHT - 1)) - 16
    rows = (
        f"Quadrant {quadrant} | Center ({xc}, {yc})",
        f"Angle {angle:+04d} deg | {direction}",
        f"Radii {INNER_RADIUS}/{OUTER_RADIUS} px | {SPOKE_COUNT} spokes",
    )
    glColor3f(*CENTER_COLOR)
    for text in rows:
        text_width = 8 * len(text)  # Each character in this font is 8 pixels wide.
        glWindowPos2i(screen_x - text_width // 2, baseline)
        for character in text:
            glutBitmapCharacter(GLUT_BITMAP_8_BY_13, ord(character))
        baseline -= 17
        glColor3f(1.0, 1.0, 1.0)


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glBegin(GL_POINTS)
    glColor3f(0.35, 0.35, 0.35)
    for x, y in horizontal_axis:
        glVertex2i(x, y)
    for x, y in vertical_axis:
        glVertex2i(x, y)

    glColor3f(1.0, 1.0, 1.0)
    # Positive means counterclockwise. Negative means clockwise.
    draw_rotated_wheel(RIGHT_WHEEL_CENTER, wheel_points, theta)
    draw_rotated_wheel(LEFT_WHEEL_CENTER, wheel_points, -theta)
    glEnd()

    # Both rims share this fixed center, regardless of their rotation angle.
    glPointSize(5.0)
    glColor3f(*CENTER_COLOR)
    glBegin(GL_POINTS)
    glVertex2i(*RIGHT_WHEEL_CENTER)
    glVertex2i(*LEFT_WHEEL_CENTER)
    glEnd()
    glPointSize(1.0)

    width = glutGet(GLUT_WINDOW_WIDTH)
    height = glutGet(GLUT_WINDOW_HEIGHT)
    draw_wheel_info(RIGHT_WHEEL_CENTER, theta, "I", "Counterclockwise", width, height)
    draw_wheel_info(LEFT_WHEEL_CENTER, -theta, "II", "Clockwise", width, height)
    # Swap only after the axes, wheels, and readouts have all been drawn.
    glutSwapBuffers()


def advance_rotation(_):
    global theta
    theta = (theta + 1) % 360
    glutPostRedisplay()
    glutTimerFunc(FRAME_DELAY_MS, advance_rotation, 0)


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIDTH, HEIGHT)
    glutCreateWindow(WINDOW_TITLE)

    glClearColor(0.0, 0.0, 0.0, 1.0)
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutTimerFunc(FRAME_DELAY_MS, advance_rotation, 0)
    glutMainLoop()


if __name__ == "__main__":
    main()
