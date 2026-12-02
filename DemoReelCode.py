import maya.cmds as cmds

# The present color indexes for Red, Blue, and Yellow in the recoloring tab
RED, BLUE, YELLOW = 13, 6, 17

# Name used to identify/reuse the single UI window this script creates.
WINDOW_NAME = "colorRigWindow"


# Apply an override color to a node and its shapes.
def _color(node, index):
    # Avoids duplicate names and looping
    shapes = cmds.listRelatives(node, shapes=True, fullPath=True) or []
    if not shapes and cmds.attributeQuery("overrideColor", node=node, exists=True):
        shapes = [node]
    for shape in shapes:
        cmds.setAttr(shape + ".overrideEnabled", 1)
        cmds.setAttr(shape + ".overrideColor", index)


# Picks one of the three indexed colors
def _color_index(node):
    name = node.upper()
    if "_R_" in name:
        return RED
    if "_L_" in name:
        return BLUE
    return YELLOW


# Return all descendant nodes using an explicit stack (avoids recursion limits).
def _descendants(node):
    result = []
    # Seed the stack with the node's direct children.
    stack = list(cmds.listRelatives(node, children=True, fullPath=True) or [])
    while stack:
        child = stack.pop()
        result.append(child)
        # Pushes child to continue through the stack
        stack.extend(cmds.listRelatives(child, children=True, fullPath=True) or [])
    return result


# Color every joint/control in the selected hierarchies
def color_rig():
    selected = cmds.ls(selection=True, long=True) or []
    if not selected:
        cmds.warning("Select a rig root, joints, or controls first.")
        return

    # A set dedupes nodes when hierarchies overlap
    nodes = set()
    for root in selected:
        nodes.add(root)
        nodes.update(_descendants(root))

    colored = 0
    for node in nodes:
        shapes = cmds.listRelatives(node, shapes=True) or []
        # Color joints and non-mesh shape nodes and skips meshes
        if cmds.nodeType(node) == "joint" or any(cmds.nodeType(s) != "mesh" for s in shapes):
            _color(node, _color_index(node))
            colored += 1

    print("Colored {} node(s).".format(colored))


# Delete the UI window if it exists
def _close_window(*args):
    if cmds.window(WINDOW_NAME, exists=True):
        cmds.deleteUI(WINDOW_NAME)


# Build and display the small "Color Rig" tool window.
def show_window():
    _close_window()  # Remove any stale window before rebuilding.
    cmds.window(WINDOW_NAME, title="Color Rig", widthHeight=(200, 70))
    cmds.columnLayout(adjustableColumn=True, rowSpacing=6)
    # lambda discards Maya's callback args and invokes color_rig().
    cmds.button(label="Recolor", height=30, command=lambda *_: color_rig())
    cmds.showWindow(WINDOW_NAME)


show_window()
