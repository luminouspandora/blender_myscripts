bl_info = {
    "name": "Batch Object + Mesh Prefixer",
    "author": "Millenne Noel",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > CustomTools",
    "description": "Add a prefix to selected objects and their mesh data",
    "category": "Object",
}

import bpy


class OBJECT_OT_batch_object_mesh_prefix(bpy.types.Operator):
    """Add a prefix to selected objects and their mesh datablocks"""
    bl_idname = "object.batch_object_mesh_prefix"
    bl_label = "Add Prefix"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        prefix = context.scene.batch_object_prefix.strip()

        if not prefix:
            self.report({'WARNING'}, "Enter a prefix")
            return {'CANCELLED'}

        # Normalize prefix by removing trailing underscores
        prefix = prefix.rstrip("_")

        if not prefix:
            self.report({'WARNING'}, "Enter a valid prefix")
            return {'CANCELLED'}

        formatted_prefix = prefix + "_"

        selected_objects = context.selected_objects

        if not selected_objects:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        object_count = 0
        mesh_count = 0

        # Track mesh datablocks already renamed
        processed_meshes = set()

        for obj in selected_objects:

            # Rename object if it doesn't already have the prefix
            if not obj.name.startswith(formatted_prefix):
                obj.name = formatted_prefix + obj.name
                object_count += 1

            # Rename mesh datablock for mesh objects
            if obj.type == 'MESH' and obj.data:

                mesh = obj.data

                if mesh.as_pointer() not in processed_meshes:
                    processed_meshes.add(mesh.as_pointer())

                    if not mesh.name.startswith(formatted_prefix):
                        mesh.name = formatted_prefix + mesh.name
                        mesh_count += 1

        self.report(
            {'INFO'},
            f"Objects renamed: {object_count} | "
            f"Mesh datablocks renamed: {mesh_count}"
        )

        return {'FINISHED'}


class VIEW3D_PT_batch_object_mesh_prefix(bpy.types.Panel):
    bl_label = "Batch Object + Mesh Prefixer"
    bl_idname = "VIEW3D_PT_batch_object_mesh_prefix"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        layout.label(text="Prefix:")
        layout.prop(scene, "batch_object_prefix", text="")

        layout.operator(
            "object.batch_object_mesh_prefix",
            text="Add Prefix",
            icon='FONT_DATA'
        )


def register():
    bpy.utils.register_class(OBJECT_OT_batch_object_mesh_prefix)
    bpy.utils.register_class(VIEW3D_PT_batch_object_mesh_prefix)

    bpy.types.Scene.batch_object_prefix = bpy.props.StringProperty(
        name="Prefix",
        description="Prefix to add to selected objects and mesh datablocks",
        default="FR_SOUTH"
    )


def unregister():
    bpy.utils.unregister_class(VIEW3D_PT_batch_object_mesh_prefix)
    bpy.utils.unregister_class(OBJECT_OT_batch_object_mesh_prefix)

    del bpy.types.Scene.batch_object_prefix


if __name__ == "__main__":
    register()