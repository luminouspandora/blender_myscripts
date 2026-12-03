bl_info = {
    "name": "Collection Asset Multi Tagger",
    "author": "Millenne Noel",
    "version": (1, 1),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > CustomTools",
    "description": "Apply tags and metadata to the active collection asset",
    "category": "Object",
}

import bpy


# =========================================
# OPERATOR
# =========================================

class COLLECTION_OT_ApplyAssetTags(bpy.types.Operator):
    """Apply tags and metadata to the active collection asset"""
    bl_idname = "collection.apply_asset_tags"
    bl_label = "Apply Asset Metadata + Tags"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):

        collection = context.collection

        if not collection:
            self.report({'WARNING'}, "No active collection")
            return {'CANCELLED'}

        # -----------------------------------------
        # Mark collection as asset if not already
        # -----------------------------------------

        if not collection.asset_data:
            collection.asset_mark()

        asset = collection.asset_data

        # -----------------------------------------
        # Metadata
        # -----------------------------------------

        author = context.scene.asset_author.strip()
        copyright_text = context.scene.asset_copyright.strip()
        license_text = context.scene.asset_license.strip()

        # Only overwrite if something was entered.
        if author:
            asset.author = author

        if copyright_text:
            asset.copyright = copyright_text

        if license_text:
            asset.license = license_text

        # -----------------------------------------
        # Tags
        # -----------------------------------------

        raw_tags = context.scene.asset_tags_input

        tags_added = 0

        if raw_tags.strip():

            # Convert:
            # "window, french, 3seg"
            #
            # into:
            # ["window", "french", "3seg"]

            tags = [
                tag.strip().lower()
                for tag in raw_tags.split(",")
                if tag.strip()
            ]

            existing_tags = [
                tag.name.lower()
                for tag in asset.tags
            ]

            for tag_name in tags:

                # Prevent duplicate tags
                if tag_name not in existing_tags:

                    asset.tags.new(tag_name)
                    existing_tags.append(tag_name)
                    tags_added += 1

        # -----------------------------------------
        # Report
        # -----------------------------------------

        self.report(
            {'INFO'},
            f"Updated '{collection.name}' | "
            f"{tags_added} new tag(s)"
        )

        return {'FINISHED'}


# =========================================
# PANEL
# =========================================

class COLLECTION_PT_AssetMultiTagger(bpy.types.Panel):
    bl_label = "Collection Asset Multi Tagger"
    bl_idname = "COLLECTION_PT_asset_multi_tagger"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    def draw(self, context):

        layout = self.layout
        scene = context.scene
        collection = context.collection

        # -----------------------------------------
        # Active Collection
        # -----------------------------------------

        if collection:
            layout.label(text=f"Active: {collection.name}")
        else:
            layout.label(text="No Active Collection")

        layout.separator()

        # -----------------------------------------
        # Asset Metadata
        # -----------------------------------------

        layout.label(text="Asset Metadata:")

        layout.prop(
            scene,
            "asset_author",
            text="Author"
        )

        layout.prop(
            scene,
            "asset_copyright",
            text="Copyright"
        )

        layout.prop(
            scene,
            "asset_license",
            text="License"
        )

        layout.separator()

        # -----------------------------------------
        # Tags
        # -----------------------------------------

        layout.label(text="Comma Separated Tags:")

        layout.prop(
            scene,
            "asset_tags_input",
            text=""
        )

        # -----------------------------------------
        # Apply
        # -----------------------------------------

        layout.operator(
            "collection.apply_asset_tags",
            icon='ASSET_MANAGER'
        )


# =========================================
# REGISTER
# =========================================

classes = (
    COLLECTION_OT_ApplyAssetTags,
    COLLECTION_PT_AssetMultiTagger,
)


def register():

    for cls in classes:
        bpy.utils.register_class(cls)

    # Tags
    bpy.types.Scene.asset_tags_input = bpy.props.StringProperty(
        name="Tags",
        description="Example: window, french, 3seg",
        default=""
    )

    # Asset Metadata
    bpy.types.Scene.asset_author = bpy.props.StringProperty(
        name="Author",
        description="Asset author",
        default=""
    )

    bpy.types.Scene.asset_copyright = bpy.props.StringProperty(
        name="Copyright",
        description="Asset copyright information",
        default=""
    )

    bpy.types.Scene.asset_license = bpy.props.StringProperty(
        name="License",
        description="Asset license information",
        default=""
    )


def unregister():

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Scene.asset_tags_input
    del bpy.types.Scene.asset_author
    del bpy.types.Scene.asset_copyright
    del bpy.types.Scene.asset_license


if __name__ == "__main__":
    register()