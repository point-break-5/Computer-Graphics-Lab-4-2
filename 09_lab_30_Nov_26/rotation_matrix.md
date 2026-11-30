# How the Lab 09 wheel rotation matrix works

## Translation and rotation

### Translation moves a point

To translate a point by \((t_x,t_y)\), add \(t_x\) to its x-coordinate and \(t_y\) to its y-coordinate. Applying the same translation to every point moves the whole shape while preserving its size and orientation.

$$
(x,y)\longmapsto(x+t_x,\ y+t_y),
\qquad
T(t_x,t_y)=
\begin{bmatrix}
1 & 0 & t_x\\
0 & 1 & t_y\\
0 & 0 & 1
\end{bmatrix}.
$$

For example, in Lab 09 the right wheel’s center is \((180,135)\) and its rightmost spoke tip is \((260,135)\). Translating both by \((-180,-135)\) puts the center at \((0,0)\) and the tip at \((80,0)\).

### Rotation turns a point around a pivot

A rotation changes a point’s direction from the pivot while keeping its distance from the pivot the same. For a pivot at the origin, use this matrix on the column \((x,y,1)^T\).

$$
R(\theta)=
\begin{bmatrix}
\cos\theta & -\sin\theta & 0\\
\sin\theta & \cos\theta & 0\\
0 & 0 & 1
\end{bmatrix}.
$$

A rotation of \(+90^\circ\) turns the offset \((80,0)\) counterclockwise to \((0,80)\). A rotation of \(-90^\circ\) turns it clockwise to \((0,-80)\).

### How Lab 09 combines them

For the right wheel at \(+90^\circ\), the same spoke tip goes through these positions:

$$
(260,135)
\xrightarrow{\ T(-180,-135)\ } (80,0)
\xrightarrow{\ R(90^\circ)\ } (0,80)
\xrightarrow{\ T(180,135)\ } (180,215).
$$

The tip ends 80 pixels above the original center. The program combines the three matrices as \(T(x_c,y_c)R(\theta)T(-x_c,-y_c)\), with the rightmost matrix acting first. Section 3 derives the combined matrix.

## 1. Rotate the two unit directions

A point \((x,y)\) can be built by taking \(x\) steps along \((1,0)\) and \(y\) steps along \((0,1)\). Those two vectors are the unit directions of the coordinate axes.

On a unit circle, a point at angle \(\theta\) from the positive x-axis has coordinates \((\cos\theta,\sin\theta)\). So after a counterclockwise rotation by \(\theta\):

- The x-axis unit vector \((1,0)\) becomes \((\cos\theta,\sin\theta)\).
- The y-axis unit vector \((0,1)\) starts 90° ahead, so it becomes \((\cos(90^\circ+\theta),\sin(90^\circ+\theta))=(-\sin\theta,\cos\theta)\).

The second vector is the first one turned another 90°. Visually, what was the upward direction begins to lean left as the axes turn counterclockwise. That is where the minus sign comes from.

## 2. Build the matrix from those directions

Take the same \(x\) and \(y\) steps along the new directions and add the results:

$$
(x',y') = x(\cos\theta,\sin\theta) + y(-\sin\theta,\cos\theta).
$$

Put the rotated x direction in the **first column** and the rotated y direction in the **second column**. Multiplying by the column vector \((x,y)\) scales those columns by \(x\) and \(y\), then adds them.

$$
\begin{bmatrix}x'\\y'\end{bmatrix}
=
\begin{bmatrix}
\cos\theta & -\sin\theta\\
\sin\theta & \cos\theta
\end{bmatrix}
\begin{bmatrix}x\\y\end{bmatrix}.
$$

The top row gives \(x'=x\cos\theta-y\sin\theta\). The bottom row gives \(y'=x\sin\theta+y\cos\theta\).

## 3. Rotate around the wheel's center

The 2×2 matrix in section 2 rotates a point around the origin \((0,0)\). If we apply it directly to a wheel's canvas points, the center moves too. To keep the center fixed, slides 32–34 use the wheel's center \(C=(x_c,y_c)\) as the **pivot**, the point the wheel turns around.

### 3.1 Move to the origin, rotate, and move back

Take a point \(P=(x,y)\) on the wheel. We can rotate it around \(C\) in three steps.

| Step | Coordinates | What it does |
| --- | --- | --- |
| 1. Subtract the center | \((u,v)=(x-x_c,\ y-y_c)\) | Measures the point relative to the center. The center itself becomes \((0,0)\). |
| 2. Rotate the offset | \((u',v')=(u\cos\theta-v\sin\theta,\ u\sin\theta+v\cos\theta)\) | Applies the rotation from section 2 around the temporary origin. |
| 3. Add the center | \((x',y')=(x_c+u',\ y_c+v')\) | Places the rotated point back on the canvas around the original center. |

You can check the pivot by using \(P=C\). Subtracting \(C\) gives \((0,0)\), rotation leaves that offset at \((0,0)\), and adding \(C\) returns the original center.

### 3.2 Put the three steps into one matrix

We write the point as the column \((x,y,1)^T\). The extra \(1\) lets a matrix add a translation through its last column. For example, the top row of \(T(-x_c,-y_c)\) gives \(1\cdot x+0\cdot y-x_c\cdot 1=x-x_c\).

Let \(c=\cos\theta\) and \(s=\sin\theta\). With column vectors, the rightmost matrix acts first. The first translation subtracts the center, \(R\) rotates the offset, and the last translation adds the center back.

$$
M =
\underbrace{\begin{bmatrix}1&0&x_c\\0&1&y_c\\0&0&1\end{bmatrix}}_{T(x_c,y_c)}
\underbrace{\begin{bmatrix}c&-s&0\\s&c&0\\0&0&1\end{bmatrix}}_{R(\theta)}
\underbrace{\begin{bmatrix}1&0&-x_c\\0&1&-y_c\\0&0&1\end{bmatrix}}_{T(-x_c,-y_c)}.
$$

To see where the last column comes from, substitute the offsets from step 1 into the rotation, then add the center as in step 3.

$$
\begin{aligned}
x' &= x_c+c(x-x_c)-s(y-y_c)\\
   &= cx-sy+\underbrace{x_c(1-c)+y_cs}_{\texttt{translate\_x}},\\[4pt]
y' &= y_c+s(x-x_c)+c(y-y_c)\\
   &= sx+cy+\underbrace{y_c(1-c)-x_cs}_{\texttt{translate\_y}}.
\end{aligned}
$$

The coefficients of \(x\) and \(y\) form the first two columns. The two terms independent of \(x\) and \(y\) form the last column.

$$
M = T(x_c,y_c)\,R(\theta)\,T(-x_c,-y_c)
=
\begin{bmatrix}
\cos\theta & -\sin\theta & x_c(1-\cos\theta)+y_c\sin\theta\\
\sin\theta & \cos\theta & y_c(1-\cos\theta)-x_c\sin\theta\\
0 & 0 & 1
\end{bmatrix}.
$$

Lab 09 builds \(M\) once per wheel per frame. The saved Bresenham points are offsets, such as \((80,0)\) for the rightmost spoke tip. Before multiplying, the code adds the center to recover the original canvas point. This matters because \(M\) already includes the step that subtracts the pivot.

- **Quadrant I** uses \(+\theta\), which turns counterclockwise.
- **Quadrant II** uses \(-\theta\), which turns clockwise. Cosine stays the same and sine changes sign.

### 3.3 Follow a spoke tip through the three steps

For the right wheel, the center is \((180,135)\). Its rightmost spoke tip starts at \((260,135)\), 80 pixels to the right. At \(+90^\circ\), \(c=0\) and \(s=1\), so the rotation sends \((u,v)\) to \((-v,u)\).

| Step | Right wheel at \(+90^\circ\) | Left wheel at \(-90^\circ\) |
| --- | --- | --- |
| Original tip on the canvas | \((260,135)\) | \((-100,135)\) |
| Subtract the wheel center | \((80,0)\) | \((80,0)\) |
| Rotate the offset | \((0,80)\) | \((0,-80)\) |
| Add the wheel center | \((180,215)\), above the center | \((-180,55)\), below the center |

The code gets the same right-wheel result in one multiplication. With \(c=0\) and \(s=1\), the translation terms are \(180+135=315\) and \(135-180=-45\). The first row gives \(0(260)-135+315=180\). The second row gives \(260+0(135)-45=215\).

## 4. Find it in the Python code

These assignments multiply the first two rows of the pivot matrix by the column \((x,y,1)\). The third row leaves the final coordinate equal to \(1\). [Lab 09 script](09_lab_30_Nov_26.py)

~~~python
rotated_x = x_row[0] * x + x_row[1] * y + x_row[2]
rotated_y = y_row[0] * x + y_row[1] * y + y_row[2]
glVertex2i(pixel_round(rotated_x), pixel_round(rotated_y))
~~~

Python's sine and cosine functions take radians, so the program converts the angle from degrees first. All points of a wheel use the same angle for a frame. The timer advances the angle by 1° and wraps from 359° to 0°. Each frame uses the original offsets and rounds only when plotting the final pixels, which keeps rounding errors from accumulating. The `pixel_round()` helper adds 0.5 to positive values or subtracts 0.5 from negative values before converting to an integer. For example, 2.5 becomes 3 and −2.5 becomes −3.
