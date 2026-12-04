# -*- coding: utf-8 -*-
import math
import matplotlib.patches as patches
import matplotlib.pyplot as plt


def alpha_beta_trace(
    depth, node_index, is_max, values, alpha, beta, max_depth, trace
):
    """Runs Alpha-Beta search and records node values, traversal arrows, and prunings."""
    curr = (depth, node_index)

    if depth == max_depth:
        val = values[node_index]
        trace["values"][curr] = val
        return val

    if is_max:
        best_val = -math.inf
        for child in range(2):
            child_node = (depth + 1, node_index * 2 + child)
            # Record downward exploration arrow and upward return arrow
            trace["arrows"].append((curr, child_node, "down"))
            val = alpha_beta_trace(
                depth + 1,
                node_index * 2 + child,
                False,
                values,
                alpha,
                beta,
                max_depth,
                trace,
            )
            trace["arrows"].append((child_node, curr, "up"))

            best_val = max(best_val, val)
            alpha = max(alpha, best_val)

            if beta <= alpha and child == 0:
                pruned_node = (depth + 1, node_index * 2 + 1)
                trace["pruned"].append((curr, pruned_node))
                break
    else:
        best_val = math.inf
        for child in range(2):
            child_node = (depth + 1, node_index * 2 + child)
            trace["arrows"].append((curr, child_node, "down"))
            val = alpha_beta_trace(
                depth + 1,
                node_index * 2 + child,
                True,
                values,
                alpha,
                beta,
                max_depth,
                trace,
            )
            trace["arrows"].append((child_node, curr, "up"))

            best_val = min(best_val, val)
            beta = min(beta, best_val)

            if beta <= alpha and child == 0:
                pruned_node = (depth + 1, node_index * 2 + 1)
                trace["pruned"].append((curr, pruned_node))
                break

    trace["values"][curr] = best_val
    return best_val


def draw_slide_tree(values, max_depth, trace):
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=150)
    ax.set_facecolor("white")
    ax.axis("off")

    node_blue = "#4472C4"
    edge_gray = "#A5A5A5"
    prune_red = "#C00000"

    # Compute node positions
    coords = {}
    num_leaves = 2**max_depth
    for d in range(max_depth + 1):
        count = 2**d
        span = num_leaves / count
        for i in range(count):
            coords[(d, i)] = ((i + 0.5) * span, (max_depth - d) * 1.6)

    # 1. Draw base tree edges
    for d in range(max_depth):
        for i in range(2**d):
            parent = (d, i)
            for c in range(2):
                child = (d + 1, i * 2 + c)
                x1, y1 = coords[parent]
                x2, y2 = coords[child]
                ax.plot([x1, x2], [y1, y2], color=edge_gray, lw=1.2, zorder=1)

    # 2. Draw traversal arrows parallel to edges (like in the solution slide)
    for start, end, direction in trace["arrows"]:
        x1, y1 = coords[start]
        x2, y2 = coords[end]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length  # Unit vector along edge
        px, py = -uy, ux  # Perpendicular offset vector

        # Offset slightly to the side of the main line
        offset = 0.14
        margin = 0.35
        sx = x1 + ux * margin + px * offset
        sy = y1 + uy * margin + py * offset
        ex = x2 - ux * margin + px * offset
        ey = y2 - uy * margin + py * offset

        ax.annotate(
            "",
            xy=(ex, ey),
            xytext=(sx, sy),
            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.1),
            zorder=2,
        )

    # 3. Draw red '//' pruning cutoffs across pruned branches
    for parent, child in trace["pruned"]:
        x1, y1 = coords[parent]
        x2, y2 = coords[child]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        angle = math.degrees(math.atan2(y2 - y1, x2 - x1)) + 90
        ax.text(
            mx,
            my,
            "//",
            color=prune_red,
            fontsize=15,
            fontweight="bold",
            ha="center",
            va="center",
            rotation=angle,
            zorder=4,
        )

    # 4. Draw nodes (Blue Rectangles for MAX, Blue Circles for MIN & Leaves)
    for (d, i), (x, y) in coords.items():
        if d == max_depth:
            # Leaf Circle with white number inside
            circle = patches.Circle((x, y), radius=0.26, fc=node_blue, zorder=3)
            ax.add_patch(circle)
            ax.text(
                x,
                y,
                str(values[i]),
                color="white",
                fontsize=10,
                fontweight="bold",
                ha="center",
                va="center",
                zorder=4,
            )
        elif d % 2 == 0:
            # MAX Rounded Rectangle
            rect = patches.FancyBboxPatch(
                (x - 0.25, y - 0.16),
                0.50,
                0.32,
                boxstyle="round,pad=0.04",
                fc=node_blue,
                ec="none",
                zorder=3,
            )
            ax.add_patch(rect)
        else:
            # MIN Circle
            circle = patches.Circle((x, y), radius=0.24, fc=node_blue, zorder=3)
            ax.add_patch(circle)

        # 5. Place computed internal node values beside the node in red (matching slide)
        if d < max_depth and (d, i) in trace["values"]:
            val = trace["values"][(d, i)]
            is_right_side = i % 2 == 1 and d > 0
            x_offset = 0.45 if is_right_side else -0.45
            ax.text(
                x + x_offset,
                y,
                str(val),
                color=prune_red,
                fontsize=14,
                fontweight="bold",
                ha="center",
                va="center",
                zorder=5,
            )

    # 6. Right-hand level labels: MAX [α] and MIN [β]
    for d in range(max_depth):
        label = "MAX [α]" if d % 2 == 0 else "MIN [β]"
        ax.text(
            num_leaves + 0.5,
            (max_depth - d) * 1.6,
            label,
            fontsize=11,
            color="#222222",
            va="center",
        )

    ax.set_xlim(0, num_leaves + 1.6)
    ax.set_ylim(-0.6, max_depth * 1.6 + 0.7)
    plt.tight_layout()
    plt.savefig("solution_tree.png", dpi=150)
    print("Saved exact solution diagram as 'solution_tree.png'")
    plt.show()


if __name__ == "__main__":
    raw = input(
        "Enter leaf values separated by spaces (or press Enter for default): "
    ).strip()
    leaves = (
        list(map(int, raw.split())) if raw else [10, 9, 14, 18, 5, 4, 50, 3]
    )

    tree_depth = int(math.log2(len(leaves)))
    if 2**tree_depth != len(leaves):
        print(
            "Error: Please enter a power-of-2 number of leaves (e.g., 4, 8, 16)."
        )
    else:
        trace_data = {"values": {}, "arrows": [], "pruned": []}
        root_val = alpha_beta_trace(
            0, 0, True, leaves, -math.inf, math.inf, tree_depth, trace_data
        )
        print(f"Root Node Value: {root_val}")
        draw_slide_tree(leaves, tree_depth, trace_data)


print('BIKASHITA SAHA - 1WA24CS085')
