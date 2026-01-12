from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin
from .models import (
    GeoEntityClass,
    GeoEntityProperty,
    GeoEntityPropertyItem,
    GeoEntityGeom2D,
    GeoEntityGeom3D,
    GeoEntityRelation,
    SceneMetadata,
    EntityMetadata,
)


@admin.register(GeoEntityClass)
class GeoEntityClassAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'type', 'level', 'geom_type']
    list_filter = ['type', 'level', 'geom_type']
    search_fields = ['code', 'name', 'path']


@admin.register(GeoEntityProperty)
class GeoEntityPropertyAdmin(admin.ModelAdmin):
    list_display = ['geocode_std', 'is_end', 'created_at', 'end_at', 'update_at']
    list_filter = ['is_end', 'created_at']
    search_fields = ['geocode_std']
    readonly_fields = ['created_at', 'update_at']
    fieldsets = (
        ('基本信息', {
            'fields': ('geocode_std',)
        }),
        ('属性信息', {
            'fields': ('properties',)
        }),
        ('生命周期', {
            'fields': ('is_end', 'created_at', 'end_at', 'update_at')
        }),
    )


@admin.register(GeoEntityPropertyItem)
class GeoEntityPropertyItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'is_allow_empty', 'length', 'decimal_place']
    list_filter = ['type', 'is_allow_empty']
    search_fields = ['name', 'title']


@admin.register(GeoEntityGeom2D)
class GeoEntityGeom2DAdmin(GISModelAdmin):
    list_display = ['geocode', 'created_at', 'end_at', 'update_at']
    list_filter = ['update_at']
    search_fields = ['geocode']
    readonly_fields = ['created_at', 'update_at']
    gis_widget_kwargs = {
        'attrs': {
            'default_zoom': 10,
        },
    }


@admin.register(GeoEntityGeom3D)
class GeoEntityGeom3DAdmin(admin.ModelAdmin):
    list_display = ['geocode', 'geom', 'created_at', 'end_at', 'update_at']
    list_filter = ['update_at']
    search_fields = ['geocode', 'geom']
    readonly_fields = ['created_at', 'update_at']


@admin.register(GeoEntityRelation)
class GeoEntityRelationAdmin(admin.ModelAdmin):
    list_display = ['geocode1', 'relation', 'geocode2']
    list_filter = ['relation']
    search_fields = ['geocode1', 'geocode2']


@admin.register(SceneMetadata)
class SceneMetadataAdmin(GISModelAdmin):
    list_display = ['scene_type', 'minio_bucket', 'resolution', 'collect_date', 'produce_date']
    list_filter = ['scene_type', 'collect_date', 'produce_date']
    search_fields = ['minio_bucket', 'minio_path']
    readonly_fields = ['update_date']
    fieldsets = (
        ('场景信息', {
            'fields': ('scene_type', 'resolution', 'crs')
        }),
        ('存储路径', {
            'fields': ('minio_bucket', 'minio_path')
        }),
        ('空间范围', {
            'fields': ('bbox',)
        }),
        ('时间信息', {
            'fields': ('collect_date', 'produce_date', 'update_date')
        }),
        ('扩展元数据', {
            'fields': ('metadata_json',),
            'classes': ('collapse',)
        }),
    )


@admin.register(EntityMetadata)
class EntityMetadataAdmin(admin.ModelAdmin):
    list_display = ['geocode', 'classification_code', 'data_source', 'accuracy_level', 'currency']
    list_filter = ['data_source', 'accuracy_level', 'currency']
    search_fields = ['geocode__geocode_std', 'classification_code', 'producer']
    fieldsets = (
        ('关联实体', {
            'fields': ('geocode',)
        }),
        ('分类与来源', {
            'fields': ('classification_code', 'data_source', 'accuracy_level')
        }),
        ('质量信息', {
            'fields': ('currency', 'producer', 'remarks')
        }),
        ('扩展元数据', {
            'fields': ('metadata_json',),
            'classes': ('collapse',)
        }),
    )
