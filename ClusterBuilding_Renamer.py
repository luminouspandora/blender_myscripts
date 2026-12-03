bl_info = {
    "name": "Cluster_Building_Renamer",
    "author": "Millenne Noel",
    "version": (1, 1),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > CustomTools",
    "description": "Rename cluster building objects and meshes using BLDG numbering, category, and custom append",
    "category": "Object",
}

import bpy


# =========================================
# APPEND CATEGORY PRESETS
# =========================================

def get_append_presets(self, context):
    return [
        ('NONE', "None", ""),
        ('AXIS', "AXIS", ""),
        ('BALCONIES', "Balconies", ""),
        ('BASE', "Base", ""),
        ('DOORS', "Doors", ""),
        ('SHOPDOORS', "Shopdoors", ""),
        ('FOUNDATION', "Foundation", ""),
        ('MOLDINGS', "Moldings", ""),
        ('PLINTH', "Plinth", ""),
        ('RAILINGS', "Railings", ""),
        ('ROOFS', "Roofs", ""),
        ('SHOPFRONTS', "Shopfronts", ""),
        ('SHUTTERS', "Shutters", ""),
        ('WINDOWS', "Windows", ""),

        ('CLADDINGS', "Claddings", ""),
        ('INFILLS', "Infills", ""),

        ('BOUNDARIES', "Boundaries", ""),
        ('COURTYARDS', "Courtyards", ""),
        ('FIXTURES', "Fixtures", ""),
        ('FOUNTAINS', "Fountains", ""),
        ('GARDENS', "Gardens", ""),
        ('GATES', "Gates", ""),
        ('GROUNDS', "Grounds", ""),
        ('MONUMENTS', "Monuments", ""),
        ('ORNAMENTS', "Ornaments", ""),
        ('PASSAGES', "Passages", ""),
        ('PLAYGROUNDS', "Playgrounds", ""),
        ('ROADS', "Roads", ""),
        ('SIGNAGES', "Signages", ""),
        ('SURFACE', "Surface", ""),
        ('STRUCTURE', "Structure", ""),
        ('URBAN_EQUIPMENT', "Urban Equipment", ""),
        ('VEGETATION', "Vegetation", ""),
    ]


# =========================================
# OPERATOR
# =========================================

class OBJECT_OT_ClusterBuildingRename(bpy.types.Operator):
    """Rename selected cluster buildings using BLDG numbering"""
    bl_idname = "object.cluster_building_rename"
    bl_label = "Rename Cluster Building"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):

        scene = context.scene

        prefix = scene.cluster_prefix.strip()
        building_number = scene.cluster_building_number.strip()
        preset = scene.cluster_append_preset
        custom = scene.cluster_append.strip()
        asset_number = scene.cluster_asset_number.strip()

        # -----------------------------------------
        # Validate Building Number
        # -----------------------------------------

        if not building_number:
            self.report({'WARNING'}, "Enter a building number")
            return {'CANCELLED'}

        if not building_number.isdigit():
            self.report(
                {'WARNING'},
                "Building number must contain numbers only"
            )
            return {'CANCELLED'}

        # -----------------------------------------
        # Validate Asset Number
        # -----------------------------------------

        if not asset_number:
            self.report({'WARNING'}, "Enter an asset number")
            return {'CANCELLED'}

        if not asset_number.isdigit():
            self.report(
                {'WARNING'},
                "Asset number must contain numbers only"
            )
            return {'CANCELLED'}

        building_number = int(building_number)
        asset_number = int(asset_number)

        # -----------------------------------------
        # Get Selected Objects
        # -----------------------------------------

        selected = sorted(
            context.selected_objects,
            key=lambda obj: obj.name
        )

        if not selected:
            self.report({'WARNING'}, "No objects selected")
            return {'CANCELLED'}

        # -----------------------------------------
        # Rename Selected Objects
        # -----------------------------------------

        for i, obj in enumerate(selected):

            current_number = building_number + i

            bldg_number = str(current_number).zfill(2)
            final_number = str(asset_number).zfill(2)

            parts = []

            if prefix:
                parts.append(prefix)

            # BLDG number
            parts.append(f"BLDG{bldg_number}")

            # Category
            if preset != 'NONE':
                parts.append(preset)

            # Custom append
            if custom:
                parts.append(custom)

            # Final asset number
            parts.append(final_number)

            new_name = "_".join(parts)

            # Rename object
            obj.name = new_name

            # Rename mesh
            if obj.type == 'MESH' and obj.data:

                mesh_name = new_name
                counter = 1

                while mesh_name in bpy.data.meshes:
                    mesh_name = f"{new_name}_{str(counter).zfill(3)}"
                    counter += 1

                obj.data.name = mesh_name

        # -----------------------------------------
        # Advance Building Counter (01 → 06)
        # -----------------------------------------

        next_building_number = building_number + len(selected)

        # Reset to 01 after BLDG06
        if next_building_number > 6:
            next_building_number = 1

        scene.cluster_building_number = str(
            next_building_number
        ).zfill(2)

        # -----------------------------------------
        # Report
        # -----------------------------------------

        if len(selected) == 1:

            self.report(
                {'INFO'},
                f"Renamed object to {selected[0].name}"
            )

        else:

            self.report(
                {'INFO'},
                f"Renamed {len(selected)} objects "
                f"starting at BLDG{str(building_number).zfill(2)}"
            )

        return {'FINISHED'}


# =========================================
# PANEL
# =========================================

class OBJECT_PT_ClusterBuildingRenamer(bpy.types.Panel):
    bl_label = "Cluster Building Renamer"
    bl_idname = "OBJECT_PT_cluster_building_renamer"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    def draw(self, context):

        layout = self.layout
        scene = context.scene

        layout.prop(
            scene,
            "cluster_prefix",
            text="Prefix"
        )

        layout.prop(
            scene,
            "cluster_building_number",
            text="Building"
        )

        layout.label(text="Append Category:")

        layout.prop(
            scene,
            "cluster_append_preset",
            text=""
        )

        layout.label(text="Custom Append:")

        layout.prop(
            scene,
            "cluster_append",
            text=""
        )

        layout.prop(
            scene,
            "cluster_asset_number",
            text="Asset"
        )

        layout.separator()

        layout.operator(
            "object.cluster_building_rename",
            text="Rename"
        )


# =========================================
# REGISTER
# =========================================

classes = (
    OBJECT_OT_ClusterBuildingRename,
    OBJECT_PT_ClusterBuildingRenamer,
)


def register():

    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.cluster_prefix = bpy.props.StringProperty(
        name="Prefix",
        description="Cluster prefix, e.g. FR_SOUTH_CLUS_COM_02",
        default="FR_SOUTH_CLUS_COM_02"
    )

    bpy.types.Scene.cluster_building_number = bpy.props.StringProperty(
        name="Building",
        description="Current building number",
        default="01"
    )

    bpy.types.Scene.cluster_append = bpy.props.StringProperty(
        name="Custom",
        description="Optional custom append",
        default=""
    )

    bpy.types.Scene.cluster_asset_number = bpy.props.StringProperty(
        name="Asset",
        description="Asset variant number",
        default="01"
    )

    bpy.types.Scene.cluster_append_preset = bpy.props.EnumProperty(
        name="Preset",
        items=get_append_presets
    )


def unregister():

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Scene.cluster_prefix
    del bpy.types.Scene.cluster_building_number
    del bpy.types.Scene.cluster_append
    del bpy.types.Scene.cluster_asset_number
    del bpy.types.Scene.cluster_append_preset


if __name__ == "__main__":
    register()