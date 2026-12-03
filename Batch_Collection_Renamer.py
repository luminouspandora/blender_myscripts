bl_info = {
    "name": "Batch Collection Renamer",
    "author": "Millenne Noel",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "Outliner > Right Click > Batch Collection Renamer",
    "description": "Batch rename selected collections",
    "category": "Object",
}

import bpy
import json


class OBJECT_OT_batch_collection_renamer(bpy.types.Operator):
    """Batch rename selected Outliner collections"""

    bl_idname = "object.batch_collection_renamer"
    bl_label = "Batch Collection Renamer"
    bl_options = {'REGISTER', 'UNDO'}

    selected_names: bpy.props.StringProperty(
        name="Selected Collections",
        default="[]"
    )

    operation: bpy.props.EnumProperty(
        name="Operation",
        items=[
            ('PREFIX', "Add Prefix", "Add text to the beginning"),
            ('SUFFIX', "Add Suffix", "Add text to the end"),
            ('REPLACE', "Find & Replace", "Replace matching text"),
            ('REMOVE', "Remove String", "Remove matching text"),
            ('NUMBER', "Add Numbering", "Add sequential numbering"),
            ('STRIP_SUFFIX', "Remove Blender Number Suffix", "Remove .001, .002, etc. from collection names"),
        ],
        default='PREFIX'
    )

    find_text: bpy.props.StringProperty(
        name="Find",
        default=""
    )

    replace_text: bpy.props.StringProperty(
        name="Replace With",
        default=""
    )

    prefix_text: bpy.props.StringProperty(
        name="Prefix",
        default="FR_SOUTH_"
    )

    suffix_text: bpy.props.StringProperty(
        name="Suffix",
        default=""
    )

    number_start: bpy.props.IntProperty(
        name="Start",
        default=1,
        min=0
    )

    number_digits: bpy.props.IntProperty(
        name="Digits",
        default=3,
        min=1,
        max=8
    )

    @classmethod
    def poll(cls, context):
        return (
            context.area is not None
            and context.area.type == 'OUTLINER'
        )

    def invoke(self, context, event):

        selected_ids = getattr(context, "selected_ids", [])

        collections = [
            item for item in selected_ids
            if isinstance(item, bpy.types.Collection)
        ]

        if not collections:
            self.report(
                {'WARNING'},
                "Select one or more collections in the Outliner"
            )
            return {'CANCELLED'}

        # Store names before opening the popup.
        # This preserves the original selection for execution.
        self.selected_names = json.dumps(
            sorted(set(collection.name for collection in collections))
        )

        return context.window_manager.invoke_props_dialog(
            self,
            width=420
        )

    def draw(self, context):

        layout = self.layout

        layout.label(text="Batch Collection Renamer")

        layout.prop(self, "operation")

        layout.separator()

        if self.operation == 'PREFIX':
            layout.prop(self, "prefix_text")

        elif self.operation == 'SUFFIX':
            layout.prop(self, "suffix_text")

        elif self.operation == 'REPLACE':
            layout.prop(self, "find_text")
            layout.prop(self, "replace_text")

        elif self.operation == 'REMOVE':
            layout.prop(self, "find_text")

        elif self.operation == 'NUMBER':
            layout.prop(self, "number_start")
            layout.prop(self, "number_digits")
            
        elif self.operation == 'STRIP_SUFFIX':
            layout.label(text="Removes trailing .001, .002, etc.")

        layout.separator()

        names = json.loads(self.selected_names or "[]")
        layout.label(
            text=f"Selected collections: {len(names)}",
            icon='OUTLINER_COLLECTION'
        )


    def execute(self, context):

        try:
            names = json.loads(self.selected_names or "[]")
        except json.JSONDecodeError:
            self.report(
                {'ERROR'},
                "Could not retrieve selected collection names."
            )
            return {'CANCELLED'}

        if not names:
            self.report(
                {'WARNING'},
                "No selected collections were stored."
            )
            return {'CANCELLED'}

        # Resolve original collection names.
        collections = [
            bpy.data.collections.get(name)
            for name in names
        ]

        collections = [
            collection for collection in collections
            if collection is not None
        ]

        if not collections:
            self.report({'WARNING'}, "No valid collections found")
            return {'CANCELLED'}

        # Deterministic numbering order.
        collections.sort(key=lambda collection: collection.name)

        renamed = 0
        skipped = 0

        if self.operation == 'PREFIX' and not self.prefix_text:
            self.report({'WARNING'}, "Enter a prefix")
            return {'CANCELLED'}

        if self.operation == 'SUFFIX' and not self.suffix_text:
            self.report({'WARNING'}, "Enter a suffix")
            return {'CANCELLED'}

        if self.operation in {'REPLACE', 'REMOVE'} and not self.find_text:
            self.report({'WARNING'}, "Enter a string to find")
            return {'CANCELLED'}

        for index, collection in enumerate(collections):

            old_name = collection.name
            new_name = old_name

            if self.operation == 'PREFIX':

                if old_name.startswith(self.prefix_text):
                    skipped += 1
                    continue

                new_name = self.prefix_text + old_name

            elif self.operation == 'SUFFIX':

                if old_name.endswith(self.suffix_text):
                    skipped += 1
                    continue

                new_name = old_name + self.suffix_text

            elif self.operation == 'REPLACE':

                if self.find_text not in old_name:
                    skipped += 1
                    continue

                new_name = old_name.replace(
                    self.find_text,
                    self.replace_text
                )

            elif self.operation == 'REMOVE':

                if self.find_text not in old_name:
                    skipped += 1
                    continue

                new_name = old_name.replace(self.find_text, "")

            elif self.operation == 'NUMBER':

                number = str(
                    self.number_start + index
                ).zfill(self.number_digits)

                new_name = f"{old_name}_{number}"

            if new_name == old_name:
                skipped += 1
                continue

            collection.name = new_name
            renamed += 1
            
            elif self.operation == 'STRIP_SUFFIX':

                import re

                new_name = re.sub(r'\.\d{3}$', '', old_name)

        self.report(
            {'INFO'},
            f"Renamed: {renamed} | Skipped: {skipped}"
        )

        return {'FINISHED'}


def draw_collection_renamer_menu(self, context):

    self.layout.separator()

    self.layout.operator_context = 'INVOKE_DEFAULT'

    self.layout.operator(
        "object.batch_collection_renamer",
        text="Batch Collection Renamer",
        icon='OUTLINER_COLLECTION'
    )


classes = (
    OBJECT_OT_batch_collection_renamer,
)


def register():

    for cls in classes:
        bpy.utils.register_class(cls)


    bpy.types.OUTLINER_MT_collection.append(
        draw_collection_renamer_menu
    )


def unregister():

    bpy.types.OUTLINER_MT_collection.remove(
        draw_collection_renamer_menu
    )

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()