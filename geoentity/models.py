"""
地理实体数据库模型
基于 GeoDatabase 模型设计，实现三化（时间空间一体化、空间属性一体化、二三维一体化）
"""

from django.contrib.gis.db import models


class GeoEntityProperty(models.Model):
    """
    地理实体属性表
    - 支持生命周期管理（生成时间、消亡时间）
    - JSONB 存储灵活语义属性
    - 历史回溯依赖生命周期字段
    """

    geocode_std = models.CharField(
        max_length=100, 
        db_index=True,
        verbose_name='空间身份编码',
        help_text='地理实体唯一标识符'
    )
    properties = models.JSONField(
        default=dict,
        verbose_name='语义属性',
        help_text='JSONB 格式存储扩展属性'
    )
    is_end = models.BooleanField(
        default=False,
        verbose_name='是否消亡',
        help_text='标记实体是否已消亡'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='生成时间',
        db_index=True
    )
    end_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='消亡时间',
        help_text='实体消亡的时间'
    )
    update_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新时间',
        db_index=True
    )
    
    class Meta:
        verbose_name = '地理实体属性'
        verbose_name_plural = '地理实体属性'
        db_table = 'geoentity_property'
        indexes = [
            models.Index(fields=['created_at', 'is_end']),
        ]
    
    def __str__(self):
        return f"{self.geocode_std}"


class GeoEntityGeom2D(models.Model):
    """
    二维图元表
    - 存储 Geometry 类型的平面空间数据
    - 采用 CGCS2000 坐标系 (SRID 4490)
    """
    
    geocode = models.CharField(
        max_length=100,
        db_index=True,
        verbose_name='空间身份编码',
        help_text='地理实体空间身份编码'
    )
    geom = models.GeometryField(
        srid=4490,
        verbose_name='几何图形',
        help_text='CGCS2000 坐标系'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='生成时间',
        db_index=True
    )
    end_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='消亡时间',
        help_text='图形消亡的时间'
    )
    update_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新时间',
        db_index=True
    )
    
    class Meta:
        verbose_name = '二维图元'
        verbose_name_plural = '二维图元'
        db_table = 'geoentity_geom'
        indexes = [
            models.Index(fields=['update_at']),
        ]
    
    def __str__(self):
        return f"{self.geocode} - 2D Geom"


class GeoEntityGeom3D(models.Model):
    """
    三维图元表
    - 存储三维模型数据引用路径
    - JSONB 存储三维属性
    """
    
    geocode = models.CharField(
        max_length=100,
        db_index=True,
        verbose_name='空间身份编码',
        help_text='地理实体空间身份编码'
    )
    geom = models.CharField(
        max_length=1000,
        verbose_name='三维模型路径',
        help_text='存储 MinIO 路径或模型引用'
    )
    attrib = models.JSONField(
        default=dict,
        verbose_name='三维属性',
        help_text='JSONB 格式存储三维模型属性'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='生成时间',
        db_index=True
    )
    end_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='消亡时间',
        help_text='图形消亡的时间'
    )
    update_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新时间',
        db_index=True
    )
    
    class Meta:
        verbose_name = '三维图元'
        verbose_name_plural = '三维图元'
        db_table = 'geoentity_geom_3d'
        indexes = [
            models.Index(fields=['update_at']),
        ]
    
    def __str__(self):
        return f"{self.geocode} - 3D Geom"


class GeoEntityRelation(models.Model):
    """
    实体关系表
    - 三元组形式（实体1 - 关系 - 实体2）
    - 存储组合、聚合、连通等语义关系
    """
    
    geocode1 = models.CharField(
        max_length=100,
        db_index=True,
        verbose_name='地理实体1',
        help_text='地理实体1的空间身份编码'
    )
    relation = models.CharField(
        max_length=100,
        verbose_name='实体关系'
    )
    geocode2 = models.CharField(
        max_length=100,
        db_index=True,
        verbose_name='地理实体2',
        help_text='地理实体2的空间身份编码'
    )
    
    class Meta:
        verbose_name = '实体关系'
        verbose_name_plural = '实体关系'
        db_table = 'geoentity_relation'
        indexes = [
            models.Index(fields=['geocode1', 'relation']),
            models.Index(fields=['geocode2', 'relation']),
        ]
    
    def __str__(self):
        return f"{self.geocode1} -{self.relation}-> {self.geocode2}"


class GeoEntityClass(models.Model):
    """
    地理实体分类与代码表
    """

    name = models.CharField(
        max_length=100,
        verbose_name='分类名称'
    )
    code = models.CharField(
        max_length=8,
        verbose_name='分类代码'
    )
    parent_code = models.CharField(
        max_length=8,
        blank=True,
        verbose_name='父分类代码'
    )
    path = models.CharField(
        max_length=200,
        verbose_name='分类路径'
    )
    type = models.CharField(
        max_length=20,
        verbose_name='类型'
    )
    level = models.SmallIntegerField(
        verbose_name='级别'
    )
    geom_type = models.CharField(
        max_length=32,
        verbose_name='图元类型'
    )
    note = models.CharField(
        max_length=1000,
        blank=True,
        verbose_name='释义'
    )
    layer = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='图层'
    )
    combined_entity = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='组合实体'
    )
    require_terrain = models.CharField(
        max_length=1000,
        blank=True,
        verbose_name='采集技术要求－地形级'
    )
    require_city = models.CharField(
        max_length=1000,
        blank=True,
        verbose_name='采集技术要求－城市级'
    )
    remark = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='备注'
    )

    class Meta:
        verbose_name = '地理实体分类与代码'
        verbose_name_plural = '地理实体分类与代码'
        db_table = 'geoentity_class'

    def __str__(self):
        return f"{self.code} - {self.name}"


class GeoEntityPropertyItem(models.Model):
    """
    地理实体属性项名称及定义表
    """

    name = models.CharField(
        max_length=100,
        verbose_name='属性项名称'
    )
    title = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='名称描述'
    )
    type = models.CharField(
        max_length=20,
        verbose_name='数据类型'
    )
    is_allow_empty = models.BooleanField(
        verbose_name='是否允许为空'
    )
    length = models.SmallIntegerField(
        null=True,
        blank=True,
        verbose_name='长度'
    )
    decimal_place = models.SmallIntegerField(
        null=True,
        blank=True,
        verbose_name='小数点位数'
    )

    class Meta:
        verbose_name = '地理实体属性项名称及定义'
        verbose_name_plural = '地理实体属性项名称及定义'
        db_table = 'geoentity_property_item'

    def __str__(self):
        return f"{self.name}"


class SceneMetadata(models.Model):
    """
    地理场景元数据表
    - 记录 DEM/DOM/TDOM/倾斜模型等场景数据的元信息
    - 关联 MinIO 存储路径
    """
    
    SCENE_TYPE_CHOICES = [
        ('DEM', 'DEM-数字高程模型(0.5m)'),
        ('DSM', 'DSM-数字表面模型(0.5m)'),
        ('DOM', 'DOM-数字正射影像(1m)'),
        ('TDOM', 'TDOM-真正射影像(0.05m)'),
        ('OSGB', 'OSGB-倾斜摄影模型'),
        ('SLPK', 'SLPK-三维场景图层'),
        ('ESLPK', 'ESLPK-增强场景图层'),
    ]
    
    scene_type = models.CharField(
        max_length=20,
        choices=SCENE_TYPE_CHOICES,
        verbose_name='场景类型'
    )
    minio_bucket = models.CharField(
        max_length=100,
        verbose_name='MinIO 存储桶',
        help_text='对应 MinIO 桶名称'
    )
    minio_path = models.CharField(
        max_length=500,
        verbose_name='文件路径',
        help_text='在 MinIO 中的完整路径'
    )
    resolution = models.FloatField(
        verbose_name='分辨率(米)',
        help_text='影像或模型的空间分辨率'
    )
    bbox = models.PolygonField(
        srid=4490,
        verbose_name='覆盖范围',
        help_text='空间覆盖边界框 (CGCS2000)'
    )
    crs = models.CharField(
        max_length=50,
        default='CGCS2000',
        verbose_name='坐标参考系统'
    )
    collect_date = models.DateField(
        verbose_name='采集时间',
        help_text='数据采集日期'
    )
    produce_date = models.DateField(
        verbose_name='生产日期',
        help_text='数据生产日期'
    )
    update_date = models.DateField(
        auto_now=True,
        verbose_name='更新日期'
    )
    metadata_json = models.JSONField(
        default=dict,
        verbose_name='扩展元数据',
        help_text='存储其他元数据信息'
    )
    
    class Meta:
        verbose_name = '地理场景元数据'
        verbose_name_plural = '地理场景元数据'
        db_table = 'scene_metadata'
        indexes = [
            models.Index(fields=['scene_type', 'collect_date']),
            models.Index(fields=['minio_bucket', 'minio_path']),
        ]
    
    def __str__(self):
        return f"{self.get_scene_type_display()} - {self.collect_date}"


class EntityMetadata(models.Model):
    """
    地理实体元数据表
    - 记录实体的分类代码、数据来源、精度等级等信息
    """
    
    DATA_SOURCE_CHOICES = [
        ('survey', '测绘'),
        ('interpret', '解译'),
        ('import', '导入'),
        ('manual', '人工采集'),
        ('auto', '自动生成'),
    ]
    
    ACCURACY_LEVEL_CHOICES = [
        ('A1', '一级精度'),
        ('A2', '二级精度'),
        ('A3', '三级精度'),
        ('B1', '乙级精度'),
        ('B2', '乙级二档'),
    ]
    
    geocode = models.OneToOneField(
        GeoEntityProperty,
        on_delete=models.CASCADE,
        related_name='metadata',
        verbose_name='关联实体'
    )
    classification_code = models.CharField(
        max_length=50,
        verbose_name='分类代码',
        help_text='符合国家标准的实体分类编码'
    )
    data_source = models.CharField(
        max_length=20,
        choices=DATA_SOURCE_CHOICES,
        verbose_name='数据来源'
    )
    accuracy_level = models.CharField(
        max_length=10,
        choices=ACCURACY_LEVEL_CHOICES,
        verbose_name='精度等级'
    )
    currency = models.DateField(
        verbose_name='现势性',
        help_text='数据的现势日期'
    )
    producer = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='生产单位'
    )
    remarks = models.TextField(
        blank=True,
        verbose_name='备注'
    )
    metadata_json = models.JSONField(
        default=dict,
        verbose_name='扩展元数据'
    )
    
    class Meta:
        verbose_name = '地理实体元数据'
        verbose_name_plural = '地理实体元数据'
        db_table = 'entity_metadata'
        indexes = [
            models.Index(fields=['classification_code']),
            models.Index(fields=['data_source', 'accuracy_level']),
        ]
    
    def __str__(self):
        return f"{self.geocode.geocode_std} - 元数据"
