
bl_info = {
    "name": "Finalize Geometry Tools",
    "author": "Millenne Noel",
    "version": (1, 2, 0),
    "blender": (5, 2, 0),
    "location": "View3D > N Panel > CustomTools",
    "description": "Batch apply modifiers on selected mesh objects",
    "category": "Object",
}

import bpy


def apply_all_modifiers(context, objects):
    # Ensure we are in Object Mode
    if context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    # Save original selection and active object
    original_active = context.view_layer.objects.active
    original_selected = list(context.selected_objects)

    applied_count = 0
    failed_count = 0
    skipped_count = 0
    processed_objects = 0
    failed_modifiers = []

    # Process selected objects
    for obj in objects:

        # Skip non-mesh objects
        if obj.type != 'MESH':
            skipped_count += 1
            continue

        processed_objects += 1

        # Snapshot modifier names before applying
        mod_names = [mod.name for mod in obj.modifiers]

        for name in mod_names:
            try:
                # Isolate context for the current object
                with context.temp_override(
                    object=obj,
                    active_object=obj,
                    selected_objects=[obj],
                    selected_editable_objects=[obj],
                ):
                    bpy.ops.object.modifier_apply(modifier=name)

                applied_count += 1

            except RuntimeError as e:
                failed_count += 1
                failed_modifiers.append(
                    f"{obj.name}: {name}"
                )
                print(
                    f"Could not apply modifier '{name}' "
                    f"on '{obj.name}': {e}"
                )

    # Restore original selection and active object
    bpy.ops.object.select_all(action='DESELECT')

    for obj in original_selected:
        try:
            obj.select_set(True)
        except ReferenceError:
            continue

    # Restore active object if it still exists in the view layer
    if (
        original_active is not None
        and original_active.name in context.view_layer.objects
    ):
        context.view_layer.objects.active = original_active

    return (
        applied_count,
        failed_count,
        skipped_count,
        processed_objects,
        failed_modifiers,
    )


class OBJECT_OT_apply_all_modifiers(bpy.types.Operator):
    bl_idname = "object.apply_all_modifiers"
    bl_label = "Apply All Modifiers"
    bl_description = "Apply all modifiers on selected mesh objects"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):

        objects = list(context.selected_objects)

        if not objects:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        (
            applied_count,
            failed_count,
            skipped_count,
            processed_objects,
            failed_modifiers,
        ) = apply_all_modifiers(context, objects)

        # Build report
        message = (
            f"Applied {applied_count} modifiers "
            f"across {processed_objects} mesh objects"
        )

        if failed_count > 0:
            message += f" | {failed_count} failed"

        if skipped_count > 0:
            message += f" | {skipped_count} non-mesh objects skipped"

        # Report warnings if any operations failed or objects were skipped
        if failed_count > 0 or skipped_count > 0:
            self.report({'WARNING'}, message)

            # Print individual failures to the console
            if failed_modifiers:
                print("\nFailed modifier applications:")
                for failure in failed_modifiers:
                    print(f"  - {failure}")

        else:
            self.report({'INFO'}, message)

        return {'FINISHED'}


class VIEW3D_PT_finalize_geometry(bpy.types.Panel):
    bl_label = "Finalize Geometry"
    bl_idname = "VIEW3D_PT_finalize_geometry"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    def draw(self, context):
        layout = self.layout

        layout.label(text="Modifiers:")
        layout.operator(
            "object.apply_all_modifiers",
            icon='MODIFIER'
        )


classes = (
    OBJECT_OT_apply_all_modifiers,
    VIEW3D_PT_finalize_geometry,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
