"""
    11/05/2026 MAN
    
    Python script to find and replace text in selected object and mesh names
 
"""

bl_info = {
    "name": "Batch Object + Mesh String Replacer",
    "author": "Millenne Noel",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > CustomTools",
    "description": "Find and replace text in selected object and mesh names",
    "category": "Object",
}

import bpy


class OBJECT_OT_batch_object_mesh_string_replace(bpy.types.Operator):
    """Find and replace text in selected object and mesh names"""
    bl_idname = "object.batch_object_mesh_string_replace"
    bl_label = "Replace Strings"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        find_text = context.scene.batch_string_find
        replace_text = context.scene.batch_string_replace

        if not find_text:
            self.report({'WARNING'}, "Enter a string to find")
            return {'CANCELLED'}

        selected_objects = context.selected_objects

        if not selected_objects:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        object_count = 0
        mesh_count = 0
        processed_meshes = set()

        for obj in selected_objects:

            # Replace matching text in object name
            if find_text in obj.name:
                obj.name = obj.name.replace(
                    find_text,
                    replace_text
                )
                object_count += 1

            # Replace matching text in mesh datablock name
            if obj.type == 'MESH' and obj.data:

                mesh = obj.data
                mesh_pointer = mesh.as_pointer()

                # Process shared mesh datablocks only once
                if mesh_pointer not in processed_meshes:
                    processed_meshes.add(mesh_pointer)

                    if find_text in mesh.name:
                        mesh.name = mesh.name.replace(
                            find_text,
                            replace_text
                        )
                        mesh_count += 1

        self.report(
            {'INFO'},
            f"Objects renamed: {object_count} | "
            f"Mesh datablocks renamed: {mesh_count}"
        )

        return {'FINISHED'}


class VIEW3D_PT_batch_object_mesh_string_replacer(bpy.types.Panel):
    bl_label = "Batch Object + Mesh String Replacer"
    bl_idname = "VIEW3D_PT_batch_object_mesh_string_replacer"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        layout.label(text="Find String:")
        layout.prop(scene, "batch_string_find", text="")

        layout.label(text="Replace With:")
        layout.prop(scene, "batch_string_replace", text="")

        layout.separator()

        layout.operator(
            "object.batch_object_mesh_string_replace",
            text="Replace Strings",
            icon='FILE_REFRESH'
        )


classes = (
    OBJECT_OT_batch_object_mesh_string_replace,
    VIEW3D_PT_batch_object_mesh_string_replacer,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.batch_string_find = bpy.props.StringProperty(
        name="Find String",
        description="Text to search for in object and mesh names",
        default=""
    )

    bpy.types.Scene.batch_string_replace = bpy.props.StringProperty(
        name="Replace With",
        description="Replacement text",
        default=""
    )


def unregister():
    del bpy.types.Scene.batch_string_find
    del bpy.types.Scene.batch_string_replace

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()