import bpy
import math

def generate_rounded_rectangle(length=4.0, width=4.0, thickness=0.4, bevel_radius=0.15, bevel_segments=4):
    """
    Generates a modular low-poly rounded rectangle tile/platform.
    Dimensions map to: X = width, Y = length, Z = thickness.
    """
    
    # ---------------------------------------------------------
    # 1. COLLECTION SETUP (Organization)
    # ---------------------------------------------------------
    col_name = "Apex_Rush_Modular_Assets"
    if col_name not in bpy.data.collections:
        new_col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(new_col)
    target_col = bpy.data.collections[col_name]

    # Ensure we are in Object Mode and deselect everything
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')

    # ---------------------------------------------------------
    # 2. BASE GEOMETRY GENERATION
    # ---------------------------------------------------------
    # Create a base cube with a size of 1m at the absolute center
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    platform = bpy.context.active_object
    platform.name = "SM_Rounded_Platform"

    # Scale the cube to match the requested parameterized dimensions
    platform.scale = (width, length, thickness)

    # CRITICAL: Apply scale before beveling so the rounded corners are uniform, not stretched
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # ---------------------------------------------------------
    # 3. BEVEL & ROUNDED EDGES
    # ---------------------------------------------------------
    # Add the Bevel Modifier
    bevel_mod = platform.modifiers.new(name="Procedural_Bevel", type='BEVEL')
    bevel_mod.width = bevel_radius
    bevel_mod.segments = bevel_segments
    bevel_mod.limit_method = 'ANGLE' # Only bevel sharp edges (keeps flat faces pristine)
    bevel_mod.angle_limit = math.radians(30)

    # Apply the Bevel modifier to bake the destructive geometry
    bpy.ops.object.modifier_apply(modifier=bevel_mod.name)

    # ---------------------------------------------------------
    # 4. OPTIMIZATION, NORMALS, & SHADING
    # ---------------------------------------------------------
    # Recalculate normals to ensure they point outward cleanly
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # Apply Smooth Shading globally
    bpy.ops.object.shade_smooth()
    
    # Constrain shading with Auto-Smooth (~40 degrees) to keep top/bottom flat
    # Note: Handles Blender API differences between pre-4.1 and 4.1+
    if hasattr(platform.data, "use_auto_smooth"):
        platform.data.use_auto_smooth = True
        platform.data.auto_smooth_angle = math.radians(40)
    else:
        # For Blender 4.1+, Auto-smooth is handled via standard modifiers
        smooth_mod = platform.modifiers.new(name="Smooth by Angle", type='SMOOTH_BY_ANGLE')
        smooth_mod.angle = math.radians(40)

    # Add Triangulate Modifier for direct Roblox Studio Engine compatibility
    # Left unapplied in the stack so it executes on export
    platform.modifiers.new(name="Triangulate", type='TRIANGULATE')

    # ---------------------------------------------------------
    # 5. ORGANIZE IN OUTLINER
    # ---------------------------------------------------------
    # Unlink from default collection(s) and link cleanly to target collection
    for coll in platform.users_collection:
        coll.objects.unlink(platform)
    target_col.objects.link(platform)

    # Ensure pivot point remains exactly at (0,0,0)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    print(f"[{platform.name}] generated successfully and linked to '{col_name}'.")

# Execute the function with default dimensions mapped to studs/meters
if __name__ == "__main__":
    generate_rounded_rectangle(length=4.0, width=4.0, thickness=0.4, bevel_radius=0.15, bevel_segments=4)