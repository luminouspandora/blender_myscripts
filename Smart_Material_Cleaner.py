
bl_info = {
    "name": "Smart Material Cleaner",
    "author": "Millenne Noel",
    "version": (2, 0, 0),
    "blender": (5, 2, 0),
    "location": "Shader Editor > Sidebar > CustomTools",
    "description": "Replace duplicate materials and clean unused material slots",
    "category": "Material",
}

import bpy
import re


# ---------------------------------------------------------
# DUPLICATE MATERIAL CLEANER
# ---------------------------------------------------------

class MATERIAL_OT_RemoveAndReplaceDuplicates(bpy.types.Operator):
    """Replace duplicate materials with their original materials"""
    bl_idname = "material.remove_and_replace_duplicates"
    bl_label = "Replace & Remove Duplicates"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        pattern = re.compile(r"\.(\d{3})$")

        replaced = 0
        removed = 0
        skipped = 0

        for mat in list(bpy.data.materials):
            if not pattern.search(mat.name):
                continue

            base_name = pattern.sub("", mat.name)
            base_mat = bpy.data.materials.get(base_name)

            # Preserve duplicates without a matching original
            if base_mat is None or base_mat == mat:
                skipped += 1
                continue

            # Replace references in all object material slots
            for obj in bpy.data.objects:
                if not obj.data or not hasattr(obj.data, "materials"):
                    continue

                for i, slot in enumerate(obj.data.materials):
                    if slot == mat:
                        obj.data.materials[i] = base_mat
                        replaced += 1

            # Remove duplicate only if no users remain
            if mat.users == 0:
                bpy.data.materials.remove(mat)
                removed += 1
            else:
                skipped += 1

        self.report(
            {'INFO'},
            f"Replaced {replaced} slots, removed {removed} duplicates, "
            f"skipped {skipped}"
        )

        return {'FINISHED'}


# ---------------------------------------------------------
# UNUSED MATERIAL SLOT CLEANER
# ---------------------------------------------------------

class MATERIAL_OT_RemoveUnusedSlots(bpy.types.Operator):
    """Remove material slots not assigned to any mesh polygons"""
    bl_idname = "material.remove_unused_slots"
    bl_label = "Remove Unused Material Slots"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        removed_count = 0
        processed_count = 0

        for obj in context.selected_objects:

            if obj.type != 'MESH':
                continue

            mesh = obj.data

            # Identify material indices used by polygons
            used_indices = {
                poly.material_index
                for poly in mesh.polygons
            }

            # Check object-linked and data-linked slots
            unused_indices = [
                i for i in range(len(obj.material_slots))
                if i not in used_indices
            ]

            # Remove unused slots in reverse order
            for index in reversed(unused_indices):
                obj.active_material_index = index
                bpy.context.view_layer.objects.active = obj

                with context.temp_override(
                    object=obj,
                    active_object=obj,
                    selected_objects=[obj],
                    selected_editable_objects=[obj],
                ):
                    bpy.ops.object.material_slot_remove()

                removed_count += 1

            processed_count += 1

        self.report(
            {'INFO'},
            f"Removed {removed_count} unused slots "
            f"from {processed_count} mesh objects"
        )

        return {'FINISHED'}


# ---------------------------------------------------------
# USER INTERFACE
# ---------------------------------------------------------

class MATERIAL_PT_RemoveDuplicatePanel(bpy.types.Panel):
    bl_label = "Smart Material Cleaner"
    bl_idname = "MATERIAL_PT_remove_duplicate_panel"
    bl_space_type = 'NODE_EDITOR'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    @classmethod
    def poll(cls, context):
        return context.area.ui_type == 'ShaderNodeTree'

    def draw(self, context):
        layout = self.layout

        # Duplicate Material Cleanup
        box = layout.box()
        box.label(text="Duplicate Material Cleaner", icon='MATERIAL')
        box.operator(
            "material.remove_and_replace_duplicates",
            text="Replace & Remove Duplicates",
            icon='TRASH'
        )

        # Material Slot Cleanup
        box = layout.box()
        box.label(text="Material Slot Cleanup", icon='MATERIAL')
        box.operator(
            "material.remove_unused_slots",
            text="Remove Unused Slots",
            icon='TRASH'
        )


# ---------------------------------------------------------
# REGISTRATION
# ---------------------------------------------------------

classes = (
    MATERIAL_OT_RemoveAndReplaceDuplicates,
    MATERIAL_OT_RemoveUnusedSlots,
    MATERIAL_PT_RemoveDuplicatePanel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
