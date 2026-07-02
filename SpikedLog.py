import bpy
import math

def create_collection(collection_name):
    """Creates a collection if it doesn't exist and links it to the scene."""
    if collection_name not in bpy.data.collections:
        new_collection = bpy.data.collections.new(collection_name)
        bpy.context.scene.collection.children.link(new_collection)
    return bpy.data.collections[collection_name]

def generate_spiked_log(length=6.0, radius=0.4, spike_count_ring=6, ring_spacing=1.2, spike_height=0.3):
    # Ensure we are in Object mode before executing operations
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
        
    # Deselect all objects
    bpy.ops.object.select_all(action='DESELECT')
    
    # 1. Setup Collection Organization
    collection_name = "Apex_Rush_Modular_Assets"
    target_collection = create_collection(collection_name)
    
    # List to keep track of all pieces that need to be joined
    objects_to_join = []

    # 2. Main Log Geometry
    # Create the main cylinder along the X-axis, centered at origin (0,0,0)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, 
        radius=radius, 
        depth=length, 
        end_fill_type='NGON', 
        location=(0, 0, 0),
        rotation=(0, math.radians(90), 0) # Rotate 90 degrees on Y to lie horizontally along X
    )
    log = bpy.context.active_object
    log.name = "SM_Spiked_Log_Base"
    objects_to_join.append(log)
    
    # 3. End Metal Bands
    band_radius = radius * 1.08 # Slightly thicker than the log
    band_depth = 0.3
    # Position bands exactly at the far ends of the log
    band_offset = (length / 2) - (band_depth / 2) 

    # Loop twice to create bands on the left (-1) and right (1)
    for sign in [-1, 1]:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=16, 
            radius=band_radius, 
            depth=band_depth, 
            end_fill_type='NGON', 
            location=(sign * band_offset, 0, 0),
            rotation=(0, math.radians(90), 0)
        )
        band = bpy.context.active_object
        band.name = f"Log_Band_{'Right' if sign==1 else 'Left'}"
        objects_to_join.append(band)

    # 4. Spikes Generation & Distribution
    # Calculate how many rings we can fit, subtracting space taken by the end bands
    usable_length = length - (2 * band_depth) - 0.4 # Additional 0.4 for padding from edges
    num_rings = int(usable_length / ring_spacing)
    if num_rings < 1:
        num_rings = 1
    
    # Calculate starting X position so the set of rings is perfectly centered
    start_x = - ((num_rings - 1) * ring_spacing) / 2
    
    for i in range(num_rings):
        x_pos = start_x + (i * ring_spacing)
        
        # Alternate rotation for each adjacent ring to create a staggered, interlaced look
        ring_offset_angle = (math.pi / spike_count_ring) if i % 2 != 0 else 0
        
        for j in range(spike_count_ring):
            # Calculate the angle around the circumference for this specific spike
            angle = (2 * math.pi / spike_count_ring) * j + ring_offset_angle
            
            # Trigonometry to find exact surface location
            y_pos = radius * math.cos(angle)
            z_pos = radius * math.sin(angle)
            
            # The cone's Z-axis is its height pointing up. 
            # Subtracting 90 degrees (pi/2) points it outward radially from the X-axis center.
            rotation_x = angle - (math.pi / 2)
            
            bpy.ops.mesh.primitive_cone_add(
                vertices=5, # 5 vertices for low-poly stylized look
                radius1=0.15, 
                radius2=0, 
                depth=spike_height, 
                end_fill_type='NGON', 
                location=(x_pos, y_pos, z_pos),
                rotation=(rotation_x, 0, 0)
            )
            spike = bpy.context.active_object
            
            # A primitive cone's origin is at its volumetric center, not base.
            # Shift it outward slightly so the cone's base is sunken just into the log surface, avoiding gaps.
            shift_amount = (spike_height / 2) * 0.85 
            spike.location.y += shift_amount * math.cos(angle)
            spike.location.z += shift_amount * math.sin(angle)
            
            spike.name = f"Spike_{i}_{j}"
            objects_to_join.append(spike)

    # 5. Optimization & Cleanup
    # Select all generated pieces to prepare for merging
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects_to_join:
        obj.select_set(True)
    
    # Make the main log the active object so the joined mesh retains its origin and properties
    bpy.context.view_layer.objects.active = log
    
    # Join all selected parts into one single mesh object
    bpy.ops.object.join()
    final_obj = bpy.context.active_object
    final_obj.name = "SM_Spiked_Log"
    
    # Apply All Transforms (Ctrl+A -> Location, Rotation, Scale)
    # This guarantees scale is (1,1,1) and origin remains perfectly at (0,0,0)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    
    # Recalculate Normals to point outside consistently
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Shade Smooth & Auto-Smooth Setup
    bpy.ops.object.shade_smooth()
    
    # Handle Auto-Smooth compatibility across different Blender versions (<4.1 vs >=4.1)
    if hasattr(final_obj.data, "use_auto_smooth"):
        final_obj.data.use_auto_smooth = True
        final_obj.data.auto_smooth_angle = math.radians(35)
    else:
        # Blender 4.1+ replaces the property with a 'Smooth by Angle' modifier
        smooth_mod = final_obj.modifiers.new(name="Smooth by Angle", type='SMOOTH_BY_ANGLE')
        smooth_mod.angle = math.radians(35)
        
    # Add Triangulate Modifier for seamless Roblox Studio import (Game Engines prefer triangles)
    tri_mod = final_obj.modifiers.new(name="Triangulate", type='TRIANGULATE')
    tri_mod.keep_custom_normals = True
    
    # Move object to the designated Modular Assets collection
    for coll in final_obj.users_collection:
        coll.objects.unlink(final_obj)
    target_collection.objects.link(final_obj)
    
    # Final state: select the completed object
    bpy.ops.object.select_all(action='DESELECT')
    final_obj.select_set(True)
    bpy.context.view_layer.objects.active = final_obj
    
    print(f"Success: '{final_obj.name}' generated in collection '{target_collection.name}'")
    return final_obj

# Execute the function using the parameters specified in the requirements
if __name__ == "__main__":
    generate_spiked_log(
        length=6.0, 
        radius=0.4, 
        spike_count_ring=6, 
        ring_spacing=1.2, 
        spike_height=0.3
    )
