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
    glRasterPos2i,
    glVertex2i,
    glViewport,
)
from OpenGL.GLU import gluOrtho2D
from OpenGL.GLUT import (
    GLUT_BITMAP_8_BY_13,
    GLUT_DOUBLE,
    GLUT_KEY_DOWN,
    GLUT_KEY_LEFT,
    GLUT_KEY_RIGHT,
    GLUT_KEY_UP,
    GLUT_RGB,
    glutBitmapCharacter,
    glutCreateWindow,
    glutDisplayFunc,
    glutInit,
    glutInitDisplayMode,
    glutInitWindowSize,
    glutMainLoop,
    glutPostRedisplay,
    glutReshapeFunc,
    glutSpecialFunc,
    glutSwapBuffers,
)

WIDTH, HEIGHT = 960, 540
WINDOW_TITLE = b"Lab 10 - Orthographic Cube"
CUBE_SIZE = 200
CUBE_CENTER = (0, 0, 0)
ANGLE_STEP = 5
orientation = (
    (1, 0, 0, 0),
    (0, 1, 0, 0),
    (0, 0, 1, 0),
    (0, 0, 0, 1),
)
last_turn = "None"

AXIS_COLOR = (0.55, 0.55, 0.55)
LABEL_COLOR = (0.90, 0.90, 0.90)
FRONT_FACE_COLOR = (0.30, 0.90, 1.00)  # Cyan
REAR_FACE_COLOR = (1.00, 0.65, 0.25)   # Orange
CONNECTING_COLOR = (0.85, 0.55, 1.00)  # Purple

# Project along the Z axis onto the XY plane. The homogeneous w stays 1.
PARALLEL_PROJECTION = (
    (1, 0, 0, 0),
    (0, 1, 0, 0),
    (0, 0, 0, 0),
    (0, 0, 0, 1),
)

# Four front edges, four rear edges, then four edges joining the faces.
CUBE_EDGES = (
    (0, 1, FRONT_FACE_COLOR),
    (1, 2, FRONT_FACE_COLOR),
    (2, 3, FRONT_FACE_COLOR),
    (3, 0, FRONT_FACE_COLOR),
    (4, 5, REAR_FACE_COLOR),
    (5, 6, REAR_FACE_COLOR),
    (6, 7, REAR_FACE_COLOR),
    (7, 4, REAR_FACE_COLOR),
    (0, 4, CONNECTING_COLOR),
    (1, 5, CONNECTING_COLOR),
    (2, 6, CONNECTING_COLOR),
    (3, 7, CONNECTING_COLOR),
)


def reshape(width, height):
    # Fit the centered canvas without stretching the cube into a rectangle.
    scale = min(width / WIDTH, height / HEIGHT)
    view_width = max(1, int(WIDTH * scale))
    view_height = max(1, int(HEIGHT * scale))
    glViewport((width - view_width) // 2, (height - view_height) // 2,
               view_width, view_height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(-WIDTH / 2, WIDTH / 2, -HEIGHT / 2, HEIGHT / 2)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def pixel_round(value):
    # int() truncates toward zero. Adjust by half a pixel first.
    if value < 0:
        return int(value - 0.5)
    return int(value + 0.5)


def multiply_point(matrix, point):
    # Multiply each row of the 4x4 matrix by the column (x, y, z, w).
    x, y, z, w = point
    result = []
    for a, b, c, d in matrix:
        result.append(a * x + b * y + c * z + d * w)
    return result


def multiply_matrices(left, right):
    product = []
    for row in left:
        result_row = []
        for column in range(4):
            value = 0
            for k in range(4):
                value += row[k] * right[k][column]
            result_row.append(value)
        product.append(result_row)
    return product


def rotation_matrix_x(angle):
    radians = math.radians(angle)
    cosine = math.cos(radians)
    sine = math.sin(radians)
    return (
        (1, 0, 0, 0),
        (0, cosine, -sine, 0),
        (0, sine, cosine, 0),
        (0, 0, 0, 1),
    )


def rotation_matrix_y(angle):
    radians = math.radians(angle)
    cosine = math.cos(radians)
    sine = math.sin(radians)
    return (
        (cosine, 0, -sine, 0),
        (0, 1, 0, 0),
        (sine, 0, cosine, 0),
        (0, 0, 0, 1),
    )


def cube_vertices(size, center):
    half = size / 2
    cx, cy, cz = center
    vertices = []
    for z in (half, -half):
        # Start bottom-left, then visit bottom-right, top-right, and top-left.
        for x, y in ((-half, -half), (half, -half), (half, half), (-half, half)):
            vertices.append((cx + x, cy + y, cz + z, 1))
    return vertices


def project_to_screen(point):
    x, y, _, _ = multiply_point(PARALLEL_PROJECTION, point)
    return pixel_round(x), pixel_round(y)


def draw_line_bresenham(start, end):
    x, y = start
    end_x, end_y = end
    dx = abs(end_x - x)
    dy = abs(end_y - y)
    step_x = 1 if x < end_x else -1
    step_y = 1 if y < end_y else -1
    error = dx - dy

    while True:
        glVertex2i(x, y)
        if (x, y) == end:
            break

        # Both directions use the same error from before either coordinate changes.
        twice_error = 2 * error
        if twice_error > -dy:
            error -= dy
            x += step_x
        if twice_error < dx:
            error += dx
            y += step_y


def DrawCube(size, center):
    vertices = cube_vertices(size, center)
    cx, cy, cz = center
    rotated_points = []
    screen_points = []
    for x, y, z, w in vertices:
        # Subtract the center before rotating, then add it back before projection.
        rx, ry, rz, _ = multiply_point(orientation, (x - cx, y - cy, z - cz, w))
        rotated = (rx + cx, ry + cy, rz + cz, w)
        rotated_points.append(rotated)
        screen_points.append(project_to_screen(rotated))

    # Draw farther edges first so nearer ones win when their pixels coincide.
    edges = sorted(CUBE_EDGES,
                   key=lambda edge: rotated_points[edge[0]][2] + rotated_points[edge[1]][2])
    glBegin(GL_POINTS)
    for start, end, color in edges:
        glColor3f(*color)
        draw_line_bresenham(screen_points[start], screen_points[end])
    glEnd()
    draw_cube_markers(screen_points, center)
    draw_coordinate_key(vertices, rotated_points, screen_points)


def draw_axes():
    glColor3f(*AXIS_COLOR)
    glBegin(GL_POINTS)
    draw_line_bresenham((-WIDTH // 2, 0), (WIDTH // 2 - 1, 0))
    draw_line_bresenham((0, -HEIGHT // 2), (0, HEIGHT // 2 - 1))
    glEnd()

    # Both ends of the Z axis project to the same point at the origin.
    glPointSize(5)
    glBegin(GL_POINTS)
    glVertex2i(*project_to_screen((0, 0, 1, 1)))
    glEnd()
    glPointSize(1)


def draw_text(x, y, text):
    glRasterPos2i(x, y)
    for character in text:
        glutBitmapCharacter(GLUT_BITMAP_8_BY_13, ord(character))


def draw_cube_markers(screen_points, center):
    # Corners at different depths may project to the same pixel.
    markers = {}
    for index, point in enumerate(screen_points):
        markers.setdefault(point, []).append(f"P{index}")

    glColor3f(*LABEL_COLOR)
    glPointSize(5)
    glBegin(GL_POINTS)
    for x, y in markers:
        glVertex2i(x, y)
    glEnd()
    glPointSize(1)

    for (x, y), labels in markers.items():
        label = "/".join(labels)
        label_y = y + 9 if y >= center[1] else y - 18
        draw_text(x - 4 * len(label), label_y, label)


def draw_coordinate_key(vertices, rotated_points, screen_points):
    # Both faces show the same three stages side by side.
    front_column_x = -472
    rear_column_x = 8
    heading = f"{'ID':<4}{'Original 3D':<19}{'Rotated 3D':<23}Projected 2D"
    glColor3f(*LABEL_COLOR)
    draw_text(front_column_x, -201, heading)
    draw_text(rear_column_x, -201, heading)
    for index, (x, y, z, _) in enumerate(vertices):
        rotated_x, rotated_y, rotated_z, _ = rotated_points[index]
        screen_x, screen_y = screen_points[index]
        label = f"P{index}"
        original = f"({x:g}, {y:g}, {z:g})"
        rotated = f"({rotated_x:.1f},{rotated_y:.1f},{rotated_z:.1f})"
        projected = f"({screen_x}, {screen_y})"
        front_face = index < 4
        column_x = front_column_x if front_face else rear_column_x
        glColor3f(*(FRONT_FACE_COLOR if front_face else REAR_FACE_COLOR))
        row = f"{label:<4}{original:<19}{rotated:<23}{projected}"
        draw_text(column_x, -219 - 14 * (index % 4), row)


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    draw_axes()
    DrawCube(CUBE_SIZE, CUBE_CENTER)

    glColor3f(*LABEL_COLOR)
    draw_text(WIDTH // 2 - 27, 9, "+X")
    draw_text(-WIDTH // 2 + 10, 9, "-X")
    draw_text(9, HEIGHT // 2 - 20, "+Y")
    draw_text(9, -185, "-Y")
    draw_text(9, 9, "Z")
    draw_text(-WIDTH // 2 + 12, HEIGHT // 2 - 20,
              f"Left / Right: Y   Up / Down: X   {ANGLE_STEP} deg per press   Last turn: {last_turn}")
    draw_text(-WIDTH // 2 + 12, HEIGHT // 2 - 38, "+Z toward you | -Z into the screen")
    glutSwapBuffers()


def special_keys(key, _x, _y):
    global orientation, last_turn
    if key == GLUT_KEY_LEFT:
        # With this Y matrix, a positive angle moves the near side to the left.
        step = ANGLE_STEP
        axis = "Y"
    elif key == GLUT_KEY_RIGHT:
        step = -ANGLE_STEP
        axis = "Y"
    elif key == GLUT_KEY_UP:
        # Negative X rotation moves the near side (+Z) upward (+Y).
        step = -ANGLE_STEP
        axis = "X"
    elif key == GLUT_KEY_DOWN:
        step = ANGLE_STEP
        axis = "X"
    else:
        return

    if axis == "X":
        step_matrix = rotation_matrix_x(step)
    else:
        step_matrix = rotation_matrix_y(step)
    # Apply the key's rotation after the current orientation, around a fixed axis.
    orientation = multiply_matrices(step_matrix, orientation)
    last_turn = f"{axis} {step:+d} deg"
    glutPostRedisplay()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIDTH, HEIGHT)
    glutCreateWindow(WINDOW_TITLE)

    glClearColor(0.0, 0.0, 0.0, 1.0)
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutSpecialFunc(special_keys)
    glutMainLoop()


if __name__ == "__main__":
    main()
