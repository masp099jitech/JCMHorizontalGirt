import param
import shape
import sds2.obj as obj
import job
import girtutils.job_defaults as job_defaults
from bolt_utilities.bolt_utilities import avail_bolts_with_units
from FloatComparison import fle, flt
from fab import Fabricator
import math
from Point3D import Point3D
import JiTechAPI.Lists as Lists

param.Units('inch')

#CONVERT VALUES TO JOB DIMENSIONS
#ALL NUMERICAL PROPERTY DEFAULTS SHOULD GO THROUGH THIS
def default_job_dimension(inches):
    return round_inches_by_metric_steps(inches) if is_metric_fabricator() else inches

def round_inches_by_metric_steps(inches, first_by=1., until=30., then_by=5.):
    to_mm = 25.4
    to_in = 1./to_mm
    return round_by_until_then_by(
            inches*to_mm,
            first_by,
            until,
            then_by
            ) * to_in

def is_metric_fabricator(fabricator=None):
    return (Fabricator()
            if fabricator is None else
            fabricator
            ).dim_units == 'Metric(mm)'

def round_by_until_then_by(x, by, until, then_by):
    difference = x - until
    return (round_closest(x, by)
            if fle(difference, 0.) else
            until + round_closest(difference, then_by)
            )
    
def default_from_avail_bolts():
    arr = avail_bolts_with_units()
    if '5/8' in arr:
        return arr[arr.index('5/8')]
    return arr[0]

def round_closest(x, y):
    return round_down(x, y) if flt(x%y, y/2.) else round_up(x, y)

def round_up(x, y):
    return y * math.ceil(x/y)

def round_down(x, y):
    return y * math.floor(x/y)

def add_property(Class, attr, default):
    underlying_attr = '_' + attr
    _property = property(
            lambda self: getattr(self, underlying_attr, default),
            lambda self, rhs: setattr(self, underlying_attr, rhs),
            )
    setattr(Class, attr, _property)

def add_properties(Class):
    add_property(Class,'process', False)
    add_property(Class,'End','Left')
    #DEVELOPMENT ATTRIBUTES
    add_property(Class,'trans_x',0.0)
    add_property(Class,'trans_y',0.0)
    add_property(Class,'trans_z',0.0)
    add_property(Class,'rot_x',0.0)
    add_property(Class,'rot_y',0.0)
    add_property(Class,'rot_z',0.0)
    #GENERAL PROPERTIES
    add_property(Class,'SuppMem_Thickness',0.0)
    add_property(Class,'lock_SuppMem_Thickness',False)
    #CAP PLATE PROPERTIES
    add_property(Class,'ClosurePlHeight',1.0)
    add_property(Class,'ClosurePlLength',1.0)
    add_property(Class,'ClosurePlClip',0.0)
    add_property(Class,'ClosurePlXOffset',0.0)
    add_property(Class,'ClosurePlGrade','')
    add_property(Class,'ClosurePlSurfaceFinish','')
    add_property(Class,'ClosurePlAddWeld',True)
    add_property(Class,'ClosurePlWeldSize',0.25)
    add_property(Class,'lock_ClosurePlThickness',False)
    add_property(Class,'lock_ClosurePlHeight',False)
    add_property(Class,'lock_ClosurePlLength',False)
    add_property(Class,'lock_ClosurePlClip',False)
    #END PLATE PROPERTIES
    add_property(Class,'EndPl_TopOfPlate',0)
    add_property(Class,'EndPl_PlateDepth',8)
    add_property(Class,'EndPl_TopOfPlate_flt',0.0)
    add_property(Class,'EndPl_PlateDepth_flt',8.0)
    add_property(Class,'EndPl_PlateWidthNS',9.5)
    add_property(Class,'EndPl_PlateWidthFS',9.5)
    add_property(Class,'EndPl_BoltDiameter','3/4')
    add_property(Class,'EndPl_BoltLength',0.0)
    add_property(Class,'EndPl_BoltLengthNS',0.0)
    add_property(Class,'EndPl_BoltLengthFS',0.0)
    add_property(Class,'EndPl_BoltType','A325N')
    add_property(Class,'EndPl_HoleType','Long slot')
    add_property(Class,'EndPl_Rows',2)
    add_property(Class,'EndPl_Vt2FrstHole',2)
    add_property(Class,'EndPl_VtHoleSpacing',4)
    add_property(Class,'EndPl_Vt2FrstHole_flt',2.0)
    add_property(Class,'EndPl_VtHoleSpacing_flt',4.0)
    add_property(Class,'EndPl_VtEdgeDistance',2.0)
    add_property(Class,'EndPl_VtEdgeDistance_flt',2.0)
    add_property(Class,'EndPl_BottomEdgeDistance',2)
    add_property(Class,'EndPl_BottomEdgeDistance_flt',2.0)
    add_property(Class,'EndPl_Columns',1)
    add_property(Class,'EndPl_ColumnsNS',1)
    add_property(Class,'EndPl_ColumnsFS',1)
    add_property(Class,'EndPl_GageNS',5.5)
    add_property(Class,'EndPl_GageFS',5.5)
    add_property(Class,'EndPl_HzHoleSpacing',3.0)
    add_property(Class,'EndPl_HzEdgeDistNS',4)
    add_property(Class,'EndPl_HzEdgeDistFS',4)
    add_property(Class,'EndPl_HzEdgeDistNS_flt',4.0)
    add_property(Class,'EndPl_HzEdgeDistFS_flt',4.0)
    add_property(Class,'EndPl_WeldSize',0.1875)
    add_property(Class,'EndPl_AddGrip',0.25)
    add_property(Class,'EndPl_AddGripFS',0.25)
    add_property(Class,'EndPl_AddGripNS',0.25)
    add_property(Class,'EndPl_SlotLength',5.0)
    add_property(Class,'EndPl_SlotRotation',90.0)
    add_property(Class,'EndPl_WasherPlateLenght',0.0)
    add_property(Class,'EndPl_WasherPlateLenghtNS',0.0)
    add_property(Class,'EndPl_WasherPlateLenghtFS',0.0)
    add_property(Class,'EndPl_WasherPlateWidth',0.0)
    add_property(Class,'EndPl_WasherPlateWidthNS',0.0)
    add_property(Class,'EndPl_WasherPlateWidthFS',0.0)
    add_property(Class,'EndPl_WasherPlateThickness',0.0)
    add_property(Class,'EndPl_WasherPlateThicknessNS',0.0)
    add_property(Class,'EndPl_WasherPlateThicknessFS',0.0)
    add_property(Class,'EndPl_AddBolt',True)
    add_property(Class,'EndPl_AddBoltNS','Bolted')
    add_property(Class,'EndPl_AddBoltFS','Bolted')
    add_property(Class,'EndPl_AddNS','Bolted')
    add_property(Class,'EndPl_AddFS','Bolted')
    add_property(Class,'lock_EndPl_TopOfPlate',False)
    add_property(Class,'lock_EndPl_PlateDepth',False)
    add_property(Class,'lock_EndPl_PlateWidthNS',False)
    add_property(Class,'lock_EndPl_PlateWidthFS',False)
    add_property(Class,'lock_EndPl_PlateThickness',False)
    add_property(Class,'lock_EndPl_BoltDiameter',False)
    add_property(Class,'lock_EndPl_BoltLength',False)
    add_property(Class,'lock_EndPl_HoleType',False)
    add_property(Class,'lock_EndPl_Rows',False)
    add_property(Class,'lock_EndPl_Vt2FrstHole',False)
    add_property(Class,'lock_EndPl_VtHoleSpacing',False)
    add_property(Class,'lock_EndPl_VtEdgeDistance',False)
    add_property(Class,'lock_EndPl_BottomEdgeDistance',False)
    add_property(Class,'lock_EndPl_Columns',False)
    add_property(Class,'lock_EndPl_ColumnsNS',False)
    add_property(Class,'lock_EndPl_ColumnsFS',False)
    add_property(Class,'lock_EndPl_GageNS',False)
    add_property(Class,'lock_EndPl_GageFS',False)
    add_property(Class,'lock_EndPl_HzHoleSpacing',False)
    add_property(Class,'lock_EndPl_HzEdgeDistNS',False)
    add_property(Class,'lock_EndPl_HzEdgeDistFS',False)
    add_property(Class,'lock_EndPl_WeldSize',False)
    add_property(Class,'lock_EndPl_AddGrip',False)
    add_property(Class,'lock_EndPl_AddGripNS',False)
    add_property(Class,'lock_EndPl_AddGripFS',False)
    add_property(Class,'lock_EndPl_SlotLength',False)
    add_property(Class,'lock_EndPl_SlotRotation',False)
    add_property(Class,'lock_EndPl_WasherPlateLenght',False)
    add_property(Class,'lock_EndPl_WasherPlateLenghtNS',False)
    add_property(Class,'lock_EndPl_WasherPlateLenghtFS',False)
    add_property(Class,'lock_EndPl_WasherPlateWidth',False)
    add_property(Class,'lock_EndPl_WasherPlateWidthNS',False)
    add_property(Class,'lock_EndPl_WasherPlateWidthFS',False)
    add_property(Class,'lock_EndPl_WasherPlateThickness',False)
    add_property(Class,'lock_EndPl_WasherPlateThicknessNS',False)
    add_property(Class,'lock_EndPl_WasherPlateThicknessFS',False)
    #SHEAR TAB PROPERTIES
    add_property(Class,'Shear_ConnectTo','Web')
    add_property(Class,'Shear_TopOfPlate',0.625)
    add_property(Class,'Shear_PlateLength',6.75)
    add_property(Class,'Shear_PlateWidth',5.0)
    add_property(Class,'Shear_PlateThickness',0.5)
    add_property(Class,'Shear_BoltDiameter','3/4')
    add_property(Class,'Shear_HoleType','Long slot')
    add_property(Class,'Shear_SlotLength',4.0)
    add_property(Class,'Shear_SlotRotation',0.0)
    add_property(Class,'Shear_Rows',1)
    add_property(Class,'Shear_Vt2FrstHole',4.0)
    add_property(Class,'Shear_VtHoleSpacing',1.0)
    add_property(Class,'Shear_VtHoleSpacing_flt',1.0)
    add_property(Class,'Shear_VtEdgeDistance',3.375)
    add_property(Class,'Shear_Columns',2)
    add_property(Class,'Shear_MemEdgeDist',3.25)
    add_property(Class,'Shear_HzHoleSpacing',7.0)
    add_property(Class,'Shear_HzHoleSpacing_flt',7.0)
    add_property(Class,'Shear_HzEdgeDistance',4.0)
    add_property(Class,'Shear_NSPrimaryWeldType','Fillet')
    add_property(Class,'Shear_NSPrimaryWeldSize',0.25)
    add_property(Class,'Shear_FSPrimaryWeldType','Fillet')
    add_property(Class,'Shear_FSPrimaryWeldSize',0.25)
    add_property(Class,'Shear_SecondaryWeldType','None')
    add_property(Class,'Shear_SecondaryWeldSize',0.0)
    add_property(Class,'Shear_Tolerance',0.0625)
    add_property(Class,'Shear_WasherPlateLenght',13.1875)
    add_property(Class,'Shear_WasherPlateWidth',3.0)
    add_property(Class,'Shear_WasherPlateThickness',0.375)
    add_property(Class,'Shear_NSSuppMem',0)
    add_property(Class,'Shear_FSSuppMem',0)
    add_property(Class,'Shear_NSAttachToSuppMem',True)
    add_property(Class,'Shear_FSAttachToSuppMem',True)

    add_property(Class,'Shear_SlotOnMember',True)
    add_property(Class,'lock_Shear_TopOfPlate',False)
    add_property(Class,'lock_Shear_PlateLength',False)
    add_property(Class,'lock_Shear_PlateWidth',False)
    add_property(Class,'lock_Shear_PlateThickness',False)
    add_property(Class,'lock_Shear_BoltDiameter',False)
    add_property(Class,'lock_Shear_HoleType',False)
    add_property(Class,'lock_Shear_SlotLength',False)
    add_property(Class,'lock_Shear_SlotRotation',False)
    add_property(Class,'lock_Shear_Rows',False)
    add_property(Class,'lock_Shear_Vt2FrstHole',False)
    add_property(Class,'lock_Shear_VtHoleSpacing',False)
    add_property(Class,'lock_Shear_VtEdgeDistance',False)
    add_property(Class,'lock_Shear_Columns',False)
    add_property(Class,'lock_Shear_MemEdgeDist',False)
    add_property(Class,'lock_Shear_HzHoleSpacing',False)
    add_property(Class,'lock_Shear_HzEdgeDistance',False)
    add_property(Class,'lock_Shear_NSPrimaryWeldType',False)
    add_property(Class,'lock_Shear_NSPrimaryWeldSize',False)
    add_property(Class,'lock_Shear_FSPrimaryWeldType',False)
    add_property(Class,'lock_Shear_FSPrimaryWeldSize',False)
    add_property(Class,'lock_Shear_SecondaryWeldType',False)
    add_property(Class,'lock_Shear_SecondaryWeldSize',False)
    add_property(Class,'lock_Shear_Tolerance',False)
    add_property(Class,'lock_Shear_WasherPlateLenght',False)
    add_property(Class,'lock_Shear_WasherPlateWidth',False)
    add_property(Class,'lock_Shear_WasherPlateThickness',False)
    add_property(Class,'lock_Shear_NSSuppMem',0)
    add_property(Class,'lock_Shear_FSSuppMem',0)

    #start erection plate properties
    add_property(Class, 'ErectionPlate_Height', 12.0)
    add_property(Class, 'lock_ErectionPlate_Height', False)
    add_property(Class, 'ErectionPlate_Width', 6.0)
    add_property(Class, 'ErectionPlate_Thick', .75)
    add_property(Class, 'ErectionPlate_Grade', 'A572-50')
    add_property(Class, 'ErectionPlate_ExtFlush', 'Flush')
    add_property(Class, 'ErectionPlate_WidClr', .5)
    add_property(Class, 'lock_ErectionPlate_WidClr', False)
    add_property(Class, 'ErectionPlate_LenClr', .5)
    add_property(Class, 'lock_ErectionPlate_LenClr', False)
    add_property(Class, 'ErectionPlate_WeldSize', 3/16.0)
    add_property(Class, 'ErectionPlate_WeldType', 'Fillet')
    add_property(Class, 'ErectionPlate_Extend', .5)
    add_property(Class, 'ErectionPlate_ConnOffset', 1.0)

    #end connection properties
    add_property(Class, 'EndConn_Member', 0)
    add_property(Class, 'lock_EndConn_Member', False)

    ##end preps
    add_property(Class, 'TopOperationType_End', 'None')
    add_property(Class, 'TopOperationType_End_str', 'None')
    add_property(Class, 'TopLength_', 0.0)
    add_property(Class, 'TopCope_', 0.0)
    add_property(Class, 'TopCopeRadius_', .5)
    add_property(Class, 'TopWeb_', 0.0)
    add_property(Class, 'TopLengthNS_', 0.0)
    add_property(Class, 'TopLengthFS_', 0.0)
    add_property(Class, 'TopFlangeWidth_', 0.0)
    add_property(Class, 'TopWidth_', 0.0)
    add_property(Class, 'TopReentRadius_', 0.0)
    add_property(Class, 'TopGrooveAngle_', 0.0)
    add_property(Class, 'TopNotchOffset_', 0.0)
    add_property(Class, 'TopNotchRadius_', 0.0)

    add_property(Class, 'lock_TopOperationType_End', False)
    add_property(Class, 'lock_TopLength_', False)
    add_property(Class, 'lock_TopCope_', False)
    add_property(Class, 'lock_TopCopeRadius_', False)
    add_property(Class, 'lock_TopWeb_', False)
    add_property(Class, 'lock_TopLengthNS_', False)
    add_property(Class, 'lock_TopLengthFS_', False)
    add_property(Class, 'lock_TopFlangeWidth_', False)
    add_property(Class, 'lock_TopWidth_', False)
    add_property(Class, 'lock_TopReentRadius_', False)
    add_property(Class, 'lock_TopGrooveAngle_', False)
    add_property(Class, 'lock_TopNotchOffset_', False)
    add_property(Class, 'lock_TopNotchRadius_', False)

    add_property(Class, 'BottomOperationType_End', 'None')
    add_property(Class, 'BottomOperationType_End_str', 'None')
    add_property(Class, 'BottomLength_', 0.0)
    add_property(Class, 'BottomCope_', 0.0)
    add_property(Class, 'BottomCopeRadius_', .5)
    add_property(Class, 'BottomWeb_', 0.0)
    add_property(Class, 'BottomLengthNS_', 0.0)
    add_property(Class, 'BottomLengthFS_', 0.0)
    add_property(Class, 'BottomFlangeWidth_', 0.0)
    add_property(Class, 'BottomWidth_', 0.0)
    add_property(Class, 'BottomReentRadius_', 0.0)
    add_property(Class, 'BottomGrooveAngle_', 0.0)
    add_property(Class, 'BottomNotchOffset_', 0.0)
    add_property(Class, 'BottomNotchRadius_', 0.0)

    add_property(Class, 'lock_BottomOperationType_End', False)
    add_property(Class, 'lock_BottomLength_', False)
    add_property(Class, 'lock_BottomCope_', False)
    add_property(Class, 'lock_BottomCopeRadius_', False)
    add_property(Class, 'lock_BottomWeb_', False)
    add_property(Class, 'lock_BottomLengthNS_', False)
    add_property(Class, 'lock_BottomLengthFS_', False)
    add_property(Class, 'lock_BottomFlangeWidth_', False)
    add_property(Class, 'lock_BottomWidth_', False)
    add_property(Class, 'lock_BottomReentRadius_', False)
    add_property(Class, 'lock_BottomGrooveAngle_', False)
    add_property(Class, 'lock_BottomNotchOffset_', False)
    add_property(Class, 'lock_BottomNotchRadius_', False)

#narrow side to stick is the default 
#short side is the flange
#




