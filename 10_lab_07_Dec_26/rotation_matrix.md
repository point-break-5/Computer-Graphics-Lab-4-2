# Understanding Lab 10’s rotation matrices

Lab 10 starts with eight cube corners in 3D. When you press an arrow key, the program turns those corners around the cube’s center, then projects them onto the screen. The three columns below the cube show those stages in order: **Original 3D → Rotated 3D → Projected 2D**.

## 1. Start with a 2D rotation

Imagine a point \((u,v)\) in a plane. Relative to that plane’s origin, write it as \((r\cos\phi,r\sin\phi)\), where \(r\) is its distance from the origin and \(\phi\) is its starting angle. A turn by \(\theta\) keeps \(r\) the same and changes the angle to \(\phi+\theta\).

Expanding the sine and cosine of that sum gives:

$$
\begin{aligned}
u' &= r\cos(\phi+\theta) = u\cos\theta-v\sin\theta,\\
v' &= r\sin(\phi+\theta) = u\sin\theta+v\cos\theta.
\end{aligned}
$$

Write \(c=\cos\theta\) and \(s=\sin\theta\). The first formula becomes the first matrix row, and the second formula becomes the second row:

$$
\begin{bmatrix}u'\\v'\end{bmatrix}
=
\begin{bmatrix}c&-s\\s&c\end{bmatrix}
\begin{bmatrix}u\\v\end{bmatrix}.
$$

At \(90^\circ\), \(c=0\) and \(s=1\), so \((u,v)\) becomes \((-v,u)\). For example, \((2,3)\) becomes \((-3,2)\).

## 2. Turn around X or Y in 3D

In Lab 10, \(+X\) points right, \(+Y\) points up, and \(+Z\) points toward you. An axis rotation keeps the coordinate **along** that axis fixed. The other two coordinates rotate in the plane perpendicular to it.

### Rotation about X

Keep \(x\) fixed and apply the 2D formula to the pair \((y,z)\):

$$
x'=x,\qquad y'=cy-sz,\qquad z'=sy+cz.
$$

$$
R_x(\theta)=
\begin{bmatrix}
1&0&0&0\\
0&c&-s&0\\
0&s&c&0\\
0&0&0&1
\end{bmatrix}.
$$

For a \(+90^\circ\) turn, \((2,3,4)\) becomes \((2,-4,3)\). Only \(y\) and \(z\) change.

### Rotation about Y

Keep \(y\) fixed and apply the 2D formula to the pair **\((x,z)\)**. With this convention, a positive Y angle turns \(+Z\) toward \(-X\). It corresponds to a negative right-hand angle about \(+Y\).

$$
x'=cx-sz,\qquad y'=y,\qquad z'=sx+cz.
$$

$$
R_y(\theta)=
\begin{bmatrix}
c&0&-s&0\\
0&1&0&0\\
s&0&c&0\\
0&0&0&1
\end{bmatrix}.
$$

For a \(+90^\circ\) turn, \((2,3,4)\) becomes \((-4,3,2)\). Only \(x\) and \(z\) change.

### Why the matrices have four rows and columns

The code stores a point as the column \((x,y,z,1)^T\). The extra coordinate is called \(w\). In both rotation matrices, the last row keeps \(w=1\), and the zeroes above it mean that the matrix adds no translation. This **homogeneous** form also lets the program use the same matrix-vector multiplication for projection.

In the code, the function `multiply_point()` computes one output coordinate per matrix row. For example, the first row of \(R_y\) gives \(cx + 0y - sz + 0w\).

## 3. Turn the cube around its own center

The two matrices above turn a point around the origin. For a cube centered at \(C=(c_x,c_y,c_z)\), `DrawCube()` first subtracts \(C\) from each original corner, rotates the resulting offset, then adds \(C\) back:

$$
P_{\text{rotated}}=C+R(P_{\text{original}}-C).
$$

Here \(R\) acts on the center-relative offset, with \(w=1\) in the code. For example, a size-200 cube centered at \((30,40,50)\) has \(P_0=(-70,-60,150)\). Subtracting the center gives \((-100,-100,100)\). A \(-90^\circ\) Y turn gives \((100,-100,100)\). Adding the center gives \((130,-60,150)\). The center itself stays fixed because its offset is zero.

## 4. Read one key press in the coordinate table

| Key | Matrix applied | What happens to a point on the near side at the starting view |
| --- | --- | --- |
| Right | \(R_y(-5^\circ)\) | Moves toward the right |
| Left | \(R_y(+5^\circ)\) | Moves toward the left |
| Up | \(R_x(-5^\circ)\) | Moves upward |
| Down | \(R_x(+5^\circ)\) | Moves downward |

Start the program with the default size \(200\) and center \((0,0,0)\). The front face’s bottom-left corner starts at \(P_0=(-100,-100,100)\).

**Press Right once.** With \(\cos(-5^\circ)\approx0.9962\) and \(\sin(-5^\circ)\approx-0.0872\):

$$
\begin{aligned}
x'&=(-100)(0.9962)-100(-0.0872)\approx-90.9,\\
y'&=-100,\\
z'&=(-100)(-0.0872)+100(0.9962)\approx108.3.
\end{aligned}
$$

The table now shows **Rotated 3D** \((-90.9,-100.0,108.3)\) and **Projected 2D** \((-91,-100)\). Y stays fixed during this turn. From the starting view, pressing **Up** instead gives approximately \((-100.0,-90.9,108.3)\), with X fixed.

The projection matrix copies the rotated \(x\) and \(y\), sets \(z\) to zero, and keeps \(w=1\). There is no perspective divide, so depth changes do not change the scale. The program rounds the resulting 2D positions only for Bresenham’s pixel grid. The one-decimal values in the Rotated 3D column are for display.

## 5. Mix X and Y turns

The variable `orientation` starts as the identity matrix, which leaves every point in its starting position. For each arrow press, the program builds a 5° step matrix and puts it on the **left** of the current orientation:

~~~python
orientation = multiply_matrices(step_matrix, orientation)
~~~

With column vectors, the rightmost matrix acts first. So `step_matrix * orientation * point` applies the orientation you already had, then performs the new turn around the selected fixed axis.

Order matters. For an easy-to-check example, imagine larger turns using the same directions as Right and Up:

| Order | Start | After the first turn | After the second turn |
| --- | --- | --- | --- |
| Y \(-90^\circ\), then X \(-90^\circ\) | \((0,0,1)\) | \((1,0,0)\) | \((1,0,0)\) |
| X \(-90^\circ\), then Y \(-90^\circ\) | \((0,0,1)\) | \((0,1,0)\) | \((0,1,0)\) |

The program keeps the original cube corners and applies the combined orientation each time it draws. To follow the code, read `special_keys()` for the new turn, `DrawCube()` for the center-relative rotation, and `project_to_screen()` for the final drawing coordinates. [Lab 10 script](10_lab_07_Dec_26.py)

## 6. Follow the code step by step

The line numbers below refer to the current [Lab 10 Python file](10_lab_07_Dec_26.py). Read the flow in execution order, starting with startup, then drawing a frame, then handling a key press.

### 6.1 Launch the window and prepare the canvas

1. **Set the starting values.** Lines 46–57 define the window size, the cube’s edge length and center, the 5° angle step, and the identity matrix. The identity matrix gives the cube its starting orientation. Lines 59–87 define the colors, projection matrix, and twelve edge connections. [Settings, line 46](10_lab_07_Dec_26.py#L46)
2. **Enter the program.** Lines 343–344 call `main()` when you run the file. Inside `main()`, lines 331–336 initialize GLUT, create a double-buffered RGB window, and set its background to black. [Entry point, line 343](10_lab_07_Dec_26.py#L343) · [`main()`, line 330](10_lab_07_Dec_26.py#L330)
3. **Register the callbacks.** Lines 337–340 tell GLUT which functions draw a frame, resize the canvas, and handle special keys such as the arrows. The GLUT loop calls those functions when events occur. [Callbacks, line 337](10_lab_07_Dec_26.py#L337)
4. **Set the 2D canvas.** `reshape()` computes a viewport that keeps the canvas proportions, then `gluOrtho2D()` maps centered drawing coordinates to that viewport. This OpenGL setup places the already-projected 2D points in the window. The program’s separate 4×4 projection matrix handles the cube’s 3D-to-2D conversion. [`reshape()`, line 90](10_lab_07_Dec_26.py#L90)

### 6.2 Draw one frame

1. **Clear the back buffer and draw the axes.** `display()` clears the frame, calls `draw_axes()`, then calls `DrawCube()`. The X and Y axes are horizontal and vertical Bresenham lines. Both ends of the Z axis project to the origin, so `draw_axes()` marks it with one larger point. [`display()`, line 284](10_lab_07_Dec_26.py#L284) · [`draw_axes()`, line 221](10_lab_07_Dec_26.py#L221)
2. **Build the eight original 3D corners.** `DrawCube()` calls `cube_vertices()` at line 198. That function uses (h=	ext{size}/2) and creates the front corners at (z_c+h) and the rear corners at (z_c-h). On each face, the order is bottom-left, bottom-right, top-right, top-left. Each point also has a fourth coordinate (w=1). [`cube_vertices()`, line 157](10_lab_07_Dec_26.py#L157)
3. **Rotate each corner about the cube’s center.** In `DrawCube()`, lines 202–206 subtract the center to get a local offset, multiply it by the current `orientation`, and add the center back. `multiply_point()` multiplies one row of the 4×4 matrix by the point for each output coordinate. The result is saved in `rotated_points` and later appears in the **Rotated 3D** column. [`DrawCube()`, line 197](10_lab_07_Dec_26.py#L197) · [`multiply_point()`, line 111](10_lab_07_Dec_26.py#L111)
4. **Project each rotated point to the XY plane.** Line 207 calls `project_to_screen()`. The matrix at line 66 keeps (x) and (y), sets (z=0), and keeps (w=1). `pixel_round()` adjusts by (0.5) before converting to an integer, adding for positive values and subtracting for negative ones. Those two integers go into `screen_points` and appear in the **Projected 2D** column. [`project_to_screen()`, line 168](10_lab_07_Dec_26.py#L168) · [`pixel_round()`, line 104](10_lab_07_Dec_26.py#L104)
5. **Draw the twelve edges.** Lines 209–216 sort the edges by the sum of their two rotated Z coordinates, which gives the same order as sorting by average depth. Farther edges draw first so nearer edges can cover overlapping pixels. Each edge uses its assigned face or connector color and passes its two projected endpoints to `draw_line_bresenham()`. That function plots the current pixel, stops at the endpoint, and uses one integer error value to choose whether to step in X, in Y, or in both. [Edge drawing, line 209](10_lab_07_Dec_26.py#L209) · [`draw_line_bresenham()`, line 173](10_lab_07_Dec_26.py#L173)
6. **Draw the corner IDs and coordinate table.** Lines 217–218 call `draw_cube_markers()` and `draw_coordinate_key()`. The marker function groups corners that project to the same pixel, producing a label like `P0/P4`. The key matches the original, rotated, and projected coordinates using the same vertex index. Both use `draw_text()` to place and print the labels. [`draw_cube_markers()`, line 242](10_lab_07_Dec_26.py#L242) · [`draw_coordinate_key()`, line 262](10_lab_07_Dec_26.py#L262) · [`draw_text()`, line 236](10_lab_07_Dec_26.py#L236)
7. **Show the finished frame.** Back in `display()`, lines 289–297 add the axis labels, keyboard controls, and last turn. Line 298 calls `glutSwapBuffers()` to show the completed frame. [Window labels and buffer swap, line 289](10_lab_07_Dec_26.py#L289)

### 6.3 Follow an arrow press into the next frame

1. **Choose the axis and signed step.** In `special_keys()`, lines 303–318 map Left to (Y+5^circ), Right to (Y-5^circ), Up to (X-5^circ), and Down to (X+5^circ). Other special keys return without changing the orientation. [`special_keys()`, line 301](10_lab_07_Dec_26.py#L301)
2. **Build the step matrix.** Lines 320–323 call either `rotation_matrix_x()` or `rotation_matrix_y()`. Each function converts degrees to radians, calculates sine and cosine, and places them in the correct rows of a 4×4 matrix. [`rotation_matrix_x()`, line 133](10_lab_07_Dec_26.py#L133) · [`rotation_matrix_y()`, line 145](10_lab_07_Dec_26.py#L145)
3. **Combine the turn with the current orientation.** Line 325 sets `orientation = multiply_matrices(step_matrix, orientation)`. The helper builds the product one row and column at a time, summing four products for each entry. Putting the new step on the left applies it after the existing orientation, so the newest key turns the cube about the selected fixed axis. [Update, line 325](10_lab_07_Dec_26.py#L325) · [`multiply_matrices()`, line 120](10_lab_07_Dec_26.py#L120)
4. **Request a redraw.** Lines 326–327 save the last turn for the on-screen readout and call `glutPostRedisplay()`. GLUT then calls `display()` again. The frame uses the updated orientation on the original corners, then recalculates every projected point and redraws the edges and labels. [Redraw request, line 327](10_lab_07_Dec_26.py#L327)
