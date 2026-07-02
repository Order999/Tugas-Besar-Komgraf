import bpy
import math

def hex_to_rgba(hex_value, alpha=1.0):
    """Converts a Hex color string to Blender's Linear RGB format."""
    hex_value = hex_value.lstrip('#')
    rgb = tuple(int(hex_value[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    # Apply gamma correction to match Blender's linear color space
    srgb = [pow(c, 2.2) for c in rgb]
    return (*srgb, alpha)

def generate_custom_arrow_trap():
    # ---------------------------------------------------------
    # 1. COLLECTION SETUP (Organization)
    # ---------------------------------------------------------
    col_name = "Apex_Rush_Modular_Assets"
    if col_name not in bpy.data.collections:
        new_col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(new_col)
    target_col = bpy.data.collections[col_name]

    # ---------------------------------------------------------
    # 2. MATERIAL CREATION
    # ---------------------------------------------------------
    # A. Arrow Tip (Light Metallic Grey/Blue)
    mat_tip = bpy.data.materials.new(name="Mat_Arrow_Tip")
    mat_tip.use_nodes = True
    bsdf_tip = mat_tip.node_tree.nodes.get("Principled BSDF")
    if bsdf_tip:
        bsdf_tip.inputs["Base Color"].default_value = hex_to_rgba('9bb5c9')
        bsdf_tip.inputs["Metallic"].default_value = 0.5
        bsdf_tip.inputs["Roughness"].default_value = 0.4

    # B. Fabric Band (Vibrant Red)
    mat_band = bpy.data.materials.new(name="Mat_Fabric_Band")
    mat_band.use_nodes = True
    bsdf_band = mat_band.node_tree.nodes.get("Principled BSDF")
    if bsdf_band:
        bsdf_band.inputs["Base Color"].default_value = hex_to_rgba('cc1111')
        bsdf_band.inputs["Roughness"].default_value = 0.9

    # C. Wooden Shaft (Dark Brown)
    mat_shaft = bpy.data.materials.new(name="Mat_Wood_Shaft")
    mat_shaft.use_nodes = True
    bsdf_shaft = mat_shaft.node_tree.nodes.get("Principled BSDF")
    if bsdf_shaft:
        bsdf_shaft.inputs["Base Color"].default_value = hex_to_rgba('5a3d28')
        bsdf_shaft.inputs["Roughness"].default_value = 0.8

    # Ensure we are in Object Mode and deselect everything
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')

    # ---------------------------------------------------------
    # 3. GEOMETRY GENERATION (Aligned to +Y Axis)
    # ---------------------------------------------------------
    
    # A. Wooden Shaft (Length = 4.0m, Width = 0.5m)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=10, 
        radius=0.25, 
        depth=4.0, 
        location=(0, 2.0, 0), # Center at Y=2.0 so base is exactly at 0
        rotation=(math.radians(90), 0, 0)
    )
    shaft = bpy.context.active_object
    shaft.name = "SM_Custom_Arrow_Trap"
    shaft.data.materials.append(mat_shaft)

    # B. Red Fabric Band (Length = 0.3m, slightly thicker than shaft)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, 
        radius=0.26, 
        depth=0.3, 
        location=(0, 4.15, 0), # Positioned just under the tip
        rotation=(math.radians(90), 0, 0)
    )
    band = bpy.context.active_object
    band.name = "Fabric_Band_Temp"
    band.data.materials.append(mat_band)

    # C. Spade Arrowhead (Custom procedural mesh for exact silhouette)
    # Defining vertices for a wide, flat spade with backward barbs and a center ridge
    verts = [
        (0.0,  5.0,  0.0),    # 0: Absolute Tip
        (-0.7, 3.8,  0.0),    # 1: Left Barb (sweeps back past connection)
        (0.7,  3.8,  0.0),    # 2: Right Barb
        (0.0,  4.2,  0.15),   # 3: Top Ridge Center
        (0.0,  4.2, -0.15),   # 4: Bottom Ridge Center
        (0.0,  4.2,  0.0)     # 5: Base Connection Center (intersects band)
    ]
    
    # Defining the 8 faces to make it a watertight solid
    faces = [
        (0, 2, 3), (0, 3, 1), # Top Front
        (0, 4, 2), (0, 1, 4), # Bottom Front
        (2, 5, 3), (1, 3, 5), # Top Back (Base to Barbs)
        (2, 4, 5), (1, 5, 4)  # Bottom Back (Base to Barbs)
    ]

    mesh = bpy.data.meshes.new("Spade_Tip_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    
    tip = bpy.data.objects.new("Spade_Tip_Temp", mesh)
    bpy.context.collection.objects.link(tip)
    tip.data.materials.append(mat_tip)

    # Recalculate normals for the custom mesh to ensure they point outward
    bpy.context.view_layer.objects.active = tip
    tip.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # ---------------------------------------------------------
    # 4. OPTIMIZATION & CLEANUP
    # ---------------------------------------------------------
    bpy.ops.object.select_all(action='DESELECT')
    
    # Select pieces and set shaft as active object to inherit its name
    for obj in [shaft, band, tip]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = shaft
    
    # Join into a single mesh
    bpy.ops.object.join()
    trap_mesh = bpy.context.active_object

    # Apply all transforms (Scale reads 1,1,1)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Force the pivot point to the absolute (0,0,0) cursor location
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # Apply Smooth Shading globally, then constrain with Auto-Smooth
    bpy.ops.object.shade_smooth()
    
    # Handle Blender 4.1+ modifier changes vs older API for Auto-Smooth
    if hasattr(trap_mesh.data, "use_auto_smooth"):
        trap_mesh.data.use_auto_smooth = True
        trap_mesh.data.auto_smooth_angle = math.radians(35)
    else:
        smooth_mod = trap_mesh.modifiers.new(name="Smooth by Angle", type='SMOOTH_BY_ANGLE')
        smooth_mod.angle = math.radians(35)

    # Add Triangulate Modifier for direct game-engine compatibility
    trap_mesh.modifiers.new(name="Triangulate", type='TRIANGULATE')

    # ---------------------------------------------------------
    # 5. ORGANIZE IN OUTLINER
    # ---------------------------------------------------------
    # Unlink from default collection(s) and link cleanly to target collection
    for coll in trap_mesh.users_collection:
        coll.objects.unlink(trap_mesh)
    target_col.objects.link(trap_mesh)

    print(f"[{trap_mesh.name}] generated successfully and linked to '{col_name}'.")

# Execute the function
if __name__ == "__main__":
    generate_custom_arrow_trap()