import bpy
import math

def hex_to_rgba(hex_value, alpha=1.0):
    """Converts a Hex color string to Blender's Linear RGB format."""
    hex_value = hex_value.lstrip('#')
    rgb = tuple(int(hex_value[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    # Apply gamma correction to match Blender's linear color space
    srgb = [pow(c, 2.2) for c in rgb]
    return (*srgb, alpha)

def generate_swinging_axe(total_length=6.0, blade_width=2.5, mount_radius=0.6):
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
    # 2. MATERIAL CREATION
    # ---------------------------------------------------------
    # A. Axe Blade (Steel Blue/Grey)
    mat_blade = bpy.data.materials.new(name="Mat_Axe_Blade")
    mat_blade.use_nodes = True
    mat_blade.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hex_to_rgba('8fa9c4')
    mat_blade.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.6
    mat_blade.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3

    # B. Axe Shaft (Dark Wood Brown)
    mat_shaft = bpy.data.materials.new(name="Mat_Axe_Shaft")
    mat_shaft.use_nodes = True
    mat_shaft.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hex_to_rgba('523522')
    mat_shaft.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8

    # C. Top Mount (Light Beige Stone)
    mat_mount = bpy.data.materials.new(name="Mat_Top_Mount")
    mat_mount.use_nodes = True
    mat_mount.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hex_to_rgba('c7b8a5')
    mat_mount.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9

    # D. Mount Decal (Red Pattern Placeholder for Side Circles)
    mat_decal = bpy.data.materials.new(name="Mat_Mount_Decal")
    mat_decal.use_nodes = True
    mat_decal.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hex_to_rgba('cc3333')

    # ---------------------------------------------------------
    # 3. GEOMETRY GENERATION
    # ---------------------------------------------------------
    
    # --- Piece 1: Top Mount (Heavy Cylinder with Axle Hole) ---
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=mount_radius, depth=1.4, 
        location=(0, 0, 0), rotation=(math.radians(90), 0, 0) # Aligned to Y for X-axis swinging
    )
    mount = bpy.context.active_object
    mount.name = "SM_Swinging_Axe"
    mount.data.materials.append(mat_mount)
    mount.data.materials.append(mat_decal)

    # Assign decal material to the flat side caps (normals facing Y or -Y)
    for poly in mount.data.polygons:
        if abs(poly.normal[1]) > 0.9: # Normal heavily points along Y-axis
            poly.material_index = 1

    # Create inner hole for axle using boolean difference
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=mount_radius * 0.4, depth=2.0, 
        location=(0, 0, 0), rotation=(math.radians(90), 0, 0)
    )
    hole = bpy.context.active_object
    bool_mod = mount.modifiers.new(name="Axle_Hole", type='BOOLEAN')
    bool_mod.object = hole
    bool_mod.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = mount
    bpy.ops.object.modifier_apply(modifier=bool_mod.name)
    bpy.data.objects.remove(hole, do_unlink=True) # Clean up hole cutter

    # --- Piece 2: Tapered Shaft ---
    bpy.ops.mesh.primitive_cone_add(
        vertices=12, 
        radius1=0.15, # Bottom radius
        radius2=0.22, # Top radius
        depth=total_length - mount_radius, 
        location=(0, 0, -(total_length / 2) - (mount_radius / 2))
    )
    shaft = bpy.context.active_object
    shaft.name = "Axe_Shaft_Temp"
    shaft.data.materials.append(mat_shaft)

    # --- Piece 3: Crescent Blade (Procedural Mesh) ---
    bw = blade_width / 2.0
    bz = -total_length + 1.2 # Attachment height on the Z axis
    
    # Plotting vertices to create a swept-up, double-headed crescent blade that tapers to a sharp bottom
    verts = [
        (0, 0.1, bz),          # 0: Top Center Front
        (0, -0.1, bz),         # 1: Top Center Back
        (0, 0.15, bz - 0.5),   # 2: Mid Center Front
        (0, -0.15, bz - 0.5),  # 3: Mid Center Back
        (0, 0.0, bz - 1.2),    # 4: Bottom Center (Sharp Edge)
        
        (bw * 0.6, 0.08, bz + 0.3),  # 5: Top Right Front (Curves up)
        (bw * 0.6, -0.08, bz + 0.3), # 6: Top Right Back
        (bw * 0.6, 0.08, bz - 0.2),  # 7: Mid Right Front
        (bw * 0.6, -0.08, bz - 0.2), # 8: Mid Right Back
        (bw * 0.6, 0.0, bz - 0.6),   # 9: Bottom Right (Sharp)
        
        (bw, 0.0, bz + 0.8),         # 10: Right Tip (High curve)
        
        (-bw * 0.6, 0.08, bz + 0.3), # 11: Top Left Front (Curves up)
        (-bw * 0.6, -0.08, bz + 0.3),# 12: Top Left Back
        (-bw * 0.6, 0.08, bz - 0.2), # 13: Mid Left Front
        (-bw * 0.6, -0.08, bz - 0.2),# 14: Mid Left Back
        (-bw * 0.6, 0.0, bz - 0.6),  # 15: Bottom Left (Sharp)
        
        (-bw, 0.0, bz + 0.8)         # 16: Left Tip (High curve)
    ]
    
    # Connecting vertices into solid faces
    faces = [
        (0, 5, 7, 2), (2, 7, 9, 4), (1, 3, 8, 6), (3, 4, 9, 8), (0, 1, 6, 5), # Center-Right
        (5, 10, 7), (7, 10, 9), (6, 8, 10), (8, 9, 10), (5, 6, 10),           # Right Tip
        (0, 2, 13, 11), (2, 4, 15, 13), (1, 12, 14, 3), (3, 14, 15, 4), (0, 11, 12, 1), # Center-Left
        (11, 13, 16), (13, 15, 16), (12, 16, 14), (14, 16, 15), (11, 16, 12)  # Left Tip
    ]

    mesh = bpy.data.meshes.new("Blade_Mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    
    blade = bpy.data.objects.new("Axe_Blade_Temp", mesh)
    bpy.context.collection.objects.link(blade)
    blade.data.materials.append(mat_blade)

    # Automatically fix flipped normals for the procedural mesh
    bpy.context.view_layer.objects.active = blade
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # --- Piece 4: Fixing Rivet ---
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=8, radius=0.08, depth=0.4, 
        location=(0, 0, bz - 0.1), rotation=(math.radians(90), 0, 0)
    )
    rivet = bpy.context.active_object
    rivet.name = "Rivet_Temp"
    rivet.data.materials.append(mat_blade)

    # ---------------------------------------------------------
    # 4. OPTIMIZATION & CLEANUP
    # ---------------------------------------------------------
    bpy.ops.object.select_all(action='DESELECT')
    
    # Select all parts and set Mount as active to inherit the "SM_Swinging_Axe" name
    for obj in [mount, shaft, blade, rivet]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = mount
    
    # Join into a single mesh
    bpy.ops.object.join()
    axe_mesh = bpy.context.active_object

    # Apply all transforms (Scale reads 1,1,1)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Force the pivot point to exactly (0,0,0) (Center of the top mount)
    bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # Apply Smooth Shading globally
    bpy.ops.object.shade_smooth()
    
    # Handle Blender 4.1+ modifier changes vs older API for Auto-Smooth
    if hasattr(axe_mesh.data, "use_auto_smooth"):
        axe_mesh.data.use_auto_smooth = True
        axe_mesh.data.auto_smooth_angle = math.radians(35)
    else:
        smooth_mod = axe_mesh.modifiers.new(name="Smooth by Angle", type='SMOOTH_BY_ANGLE')
        smooth_mod.angle = math.radians(35)

    # Add Triangulate Modifier for direct Roblox Studio Engine compatibility
    axe_mesh.modifiers.new(name="Triangulate", type='TRIANGULATE')

    # ---------------------------------------------------------
    # 5. ORGANIZE IN OUTLINER
    # ---------------------------------------------------------
    # Unlink from default collection(s) and link cleanly to target collection
    for coll in axe_mesh.users_collection:
        coll.objects.unlink(axe_mesh)
    target_col.objects.link(axe_mesh)

    print(f"[{axe_mesh.name}] generated successfully and linked to '{col_name}'.")

# Execute the function
if __name__ == "__main__":
    generate_swinging_axe(total_length=6.0, blade_width=2.5, mount_radius=0.6)