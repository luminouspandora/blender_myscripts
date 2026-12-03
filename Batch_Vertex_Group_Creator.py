bl_info = {
    "name": "Batch Vertex Group Tools",
    "author": "Millenne Noel",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > CustomTools",
    "description": "Batch create vertex groups and assign selected vertices",
    "category": "Object",
}

import bpy
import bmesh


def get_selected_mesh_objects(context):
    """Return selected mesh objects."""
    return [
        obj for obj in context.selected_objects
        if obj.type == 'MESH'
    ]


def get_or_create_vertex_group(obj, name):
    """Return an existing vertex group or create one."""
    group = obj.vertex_groups.get(name)

    if group is None:
        group = obj.vertex_groups.new(name=name)

    return group


class OBJECT_OT_batch_vertex_group_create_only(bpy.types.Operator):
    """Create an empty vertex group on selected mesh objects"""
    bl_idname = "object.batch_vertex_group_create_only"
    bl_label = "Create Only"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        name = context.scene.batch_vgroup_name.strip()

        if not name:
            self.report({'WARNING'}, "Enter a vertex group name")
            return {'CANCELLED'}

        created = 0
        skipped = 0

        for obj in get_selected_mesh_objects(context):
            if obj.vertex_groups.get(name):
                skipped += 1
                continue

            obj.vertex_groups.new(name=name)
            created += 1

        self.report(
            {'INFO'},
            f"Created: {created} | Existing groups skipped: {skipped}"
        )
        return {'FINISHED'}


class OBJECT_OT_batch_vertex_group_create_assign(bpy.types.Operator):
    """Create a vertex group and assign each mesh's selected vertices"""
    bl_idname = "object.batch_vertex_group_create_assign"
    bl_label = "Create + Assign"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode in {'EDIT_MESH', 'OBJECT'}

    def execute(self, context):
        name = context.scene.batch_vgroup_name.strip()

        if not name:
            self.report({'WARNING'}, "Enter a vertex group name")
            return {'CANCELLED'}

        if context.mode == 'EDIT_MESH':
            objects = [
                obj for obj in context.objects_in_mode
                if obj.type == 'MESH'
            ]
        else:
            objects = get_selected_mesh_objects(context)

        if not objects:
            self.report({'WARNING'}, "Select mesh objects")
            return {'CANCELLED'}

        # In Object Mode, selection is read from obj.data.vertices.
        # In multi-object Edit Mode, selection is read separately
        # from each object's BMesh.
        edit_mode = context.mode == 'EDIT_MESH'
        assigned_objects = 0
        assigned_vertices = 0
        empty_objects = 0

        for obj in objects:
            selected_indices = []

            if edit_mode:
                bm = bmesh.from_edit_mesh(obj.data)
                bm.verts.ensure_lookup_table()
                bm.verts.index_update()

                selected_indices = [
                    vert.index for vert in bm.verts
                    if vert.select
                ]
            else:
                selected_indices = [
                    vert.index for vert in obj.data.vertices
                    if vert.select
                ]

            if not selected_indices:
                empty_objects += 1
                continue

            group = get_or_create_vertex_group(obj, name)

            # Assign selected vertices at full weight.
            # Other vertex assignments remain unchanged.
            group.add(selected_indices, 1.0, 'REPLACE')

            assigned_objects += 1
            assigned_vertices += len(selected_indices)

        if edit_mode:
            # Refresh edit meshes after group assignment.
            for obj in objects:
                if obj.data.is_editmode:
                    bmesh.update_edit_mesh(
                        obj.data,
                        loop_triangles=False,
                        destructive=False
                    )

        self.report(
            {'INFO'},
            f"Objects assigned: {assigned_objects} | "
            f"Vertices assigned: {assigned_vertices} | "
            f"Objects without selected vertices: {empty_objects}"
        )
        return {'FINISHED'}
    
    
class OBJECT_OT_batch_vertex_group_remove_empty(bpy.types.Operator):
    """Remove vertex groups with no assigned vertices"""
    bl_idname = "object.batch_vertex_group_remove_empty"
    bl_label = "Remove Empty Groups"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):

        objects = get_selected_mesh_objects(context)

        if not objects:
            self.report({'WARNING'}, "Select one or more mesh objects")
            return {'CANCELLED'}

        removed = 0
        checked = 0

        for obj in objects:

            checked += 1

            # Collect the indices of all vertex groups
            # that actually have assigned vertices.
            used_group_indices = {
                assignment.group
                for vertex in obj.data.vertices
                for assignment in vertex.groups
            }

            # Remove groups in reverse order so that
            # removing one group does not shift the indices
            # of groups that still need to be checked.
            for group in reversed(list(obj.vertex_groups)):

                if group.index not in used_group_indices:
                    obj.vertex_groups.remove(group)
                    removed += 1

        self.report(
            {'INFO'},
            f"Objects checked: {checked} | Empty groups removed: {removed}"
        )

        return {'FINISHED'}


class VIEW3D_PT_batch_vertex_group_tools(bpy.types.Panel):
    bl_label = "Batch Vertex Group Tools"
    bl_idname = "VIEW3D_PT_batch_vertex_group_tools"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "CustomTools"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        layout.label(text="Vertex Group Name:")
        layout.prop(scene, "batch_vgroup_name", text="")

        layout.separator()

        layout.operator(
            "object.batch_vertex_group_create_only",
            text="Create Only",
            icon='ADD'
        )

        layout.operator(
            "object.batch_vertex_group_create_assign",
            text="Create + Assign",
            icon='GROUP_VERTEX'
        )
        
        
        layout.separator()

        layout.operator(
            "object.batch_vertex_group_remove_empty",
            text="Remove Empty Groups",
            icon='TRASH'
        )


classes = (
    OBJECT_OT_batch_vertex_group_create_only,
    OBJECT_OT_batch_vertex_group_create_assign,
    OBJECT_OT_batch_vertex_group_remove_empty,
    VIEW3D_PT_batch_vertex_group_tools,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.batch_vgroup_name = bpy.props.StringProperty(
        name="Vertex Group Name",
        description="Name of the vertex group",
        default="VertexGroup"
    )


def unregister():
    del bpy.types.Scene.batch_vgroup_name

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()