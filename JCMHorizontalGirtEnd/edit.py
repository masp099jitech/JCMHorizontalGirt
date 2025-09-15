import componentedit
from dialog.radio import Radio
from dialog.frame import Frame, LoadableFrame
from dialog.checkbox import Checkbox, CheckButtons
from dialog.label import Label
from dialog.hidden import Hidden
from dialog.listbox import Listbox
from dialog.entry import Entry
from dialog.entry import FloatEntry
from dialog.combobox import Combobox
from dialog.image import Image
from dialog.field import Modified
from dialog.dimension import DimensionStyled
from dialog.rules import *
import dialog.dimension as dim
from dialog.controller import DictController
from dialog.combo_choose import ChooseColor
from dialog.subdialog import Subdialog
from dialog.rules import Always, Changed
from dialog.lockablefield import LockableEntry, LockableCombobox, LockableCheckbox
import job
import dialog.checkbox as check
import dialog.choose_file as choose
import dialog.combobox as combo
import dialog.dimension as dim
import dialog.hidden as hidden
import dialog.entry as entry
import dialog.label as label
from dialog.dimension import DimensionEntry
from dialog.field import Modified
import dialog.radio as radio
from dialog.frame import Frame, Column
from dialog.rules import Changed, Validate, assign, expr, Always, Disable
from tkinter import TOP,BOTTOM,RIGHT,LEFT,NO,YES, W,NW,E, W
import sds2.obj as obj
import sds2.utility.gadget_protocol as gp
import shape
import os

from . import state
from dialog.attributecontrollers import ComboboxController
from dimension_routines import dtodim, dimtod
from .end_connection import EndConnection
from materialfile import MaterialFile
from auto_entry.auto_entry import AutoEntry, AutoCombobox
from dialog.dimension import DimensionStyled
import model
import job
from bolt_utilities.bolt_utilities import avail_bolts_with_units
from dialog.entry import IntEntry

MAIN_ID = '35ac5599-d57b-461e-a3dc-52450faf1f10' 
GENERAL_ID = 'd24429bb-810a-4836-9014-9290fff52464'
GRAPHICAL_ID = 'd6b8278b-1875-4be0-bde3-4bab8399c68a' 
ID2 = 'f3730684-99d4-4e81-b150-6eab77a3d8d2' 

default_label_width = 35

gradeList = list(job.Job().steel_grades("Plate").keys())

YES_OR_NO = ["Yes", "No"]
ENDS = ["Both", "Left", "Right"]
weldType = ['Fillet',]
##END_CONN_TYPES = ['Plain end', 'Angle', 'WTee', 'Plate', 'Erection Plate'] 
END_CONN_TYPES = ['Plain end', 'Erection Plate','Shear','End Plate','End Plate Plus Shear'] 

def _CreateCustomMultiEditableUI_common(self, model, gadget_factory):
    primaries = []
    primaries_append = primaries.append
    for m in model:
        m_primary = m.primary
        is_primary = m is m_primary or m.uuid == m_primary.uuid
        if not is_primary:
            primaries_append(m_primary)
            m.__dict__ = m_primary.cPickle_copy().__dict__
            m.ResetMaterialCreationPhases()  # don't store the design more than once
    primaries.extend(model)
    self_class = self.__class__
    self_class_name = self_class.__name__
    self_module_class = '%s_%s' % (self_class.__module__, self_class_name)
    unique_main_column_fold_id = self.MultiCreateUIFoldID()  # what if standalone multi edit of left and right??
    common_column_fold_id = self_module_class 
    is_single_edit = len(model) == 1
    if is_single_edit:
        column_description = self.Description()
    else:
        all_same = all(unique_main_column_fold_id == o.MultiCreateUIFoldID() for o in model[1:])
        if all_same:
            end_index = getattr(self, 'Endid', None)
            if end_index == 0:
                column_description = 'Left End JCM'
            elif end_index == 1:
                column_description = 'Right End JCM'
            else:
                column_description = '%s(x%s)' % (self.UserStr, len(primaries))
        else:
            column_description = '%s(x%s)' % (self.UserStr, len(primaries))
    is_end_conn = isinstance(self, EndConnection)
    sort_key = '' if is_end_conn else self_module_class
    column_form_name = self_module_class + '_column'
    primaries_controller = gp.SyncSubdialogController(primaries)
    main_column = gadget_factory.LoadSaveColumn(primaries_controller,None,column_description,sort_key,unique_main_column_fold_id + column_description,column_form_name)
    return (primaries,primaries_controller,main_column,common_column_fold_id + column_description,is_end_conn,)

class ScreenController:

    def member_end_info_frame(self,frame):
        frame.label_width = default_label_width
        setattr(self,'elevation',dim.DimensionEntry(frame, 'elevation', 'default', 'Elevation:'))
        setattr(self,'main_material_setback', dim.DimensionEntry(frame, 'main_material_setback', 'default', 'Setback:'))
        '''
        setattr(self,'_shared_connection_setting',LockableCombobox(frame,'_lock_is_primary','_shared_connection_setting',['Primary','Secondary'],'Shared Connection Role:'))
        setattr(self,'elevation',dim.DimensionEntry(frame, 'elevation', 'default', 'Elevation:'))
        setattr(self,'_setback_type',Combobox(frame,'_setback_type',['Material Setback','Minus Dimension']))
        setattr(self,'main_material_setback',LockableEntry(frame, '_lock_setback','main_material_setback',DimensionStyled(), 'Material Setback:'))
        setattr(self,'_minusDim',Entry(frame,'_minusDim', DimensionStyled(), 'Minus Dimension:'))
        '''

    def end_leaf(self,Class, frame):#STANDALONE
        frame.label_width = default_label_width
        setattr(self,'graphical',Checkbox(frame, 'graphical', "Graphical"))
        Label(frame,'This is the correct member ui')
        setattr(self,'process',Checkbox(frame, 'process', "Process"))
        getattr(self,'process').AddRule(Changed, self.SetToTrue())

    def conn_type_leaf(self, Class, frame):
        frame.label_width = default_label_width
        setattr(self, 'Connection', Combobox(frame, 'Connection', END_CONN_TYPES, 'Input connection type:'))
        setattr(self, 'SuppMem_Thickness',LockableEntry(frame,'lock_SuppMem_Thickness','SuppMem_Thickness',DimensionStyled(),'SuppMem Thickness:'))

    def conn_specs_leaf(self, Class, frame):
        setattr(self, 'EndConn_Location', Combobox(frame, 'EndConn_Location', ['Above', 'Below'], 'Conection Location:'))
        setattr(self, 'EndConn_Length', Entry(frame, 'EndConn_Length', DimensionStyled(), 'Length'))
        setattr(self, 'EndConn_ToColumn', Combobox(frame, 'EndConn_ToColumn', ['Bolted','Welded'], 'Attachment to column:'))
        setattr(self, 'EndConn_ToGirt', Combobox(frame, 'EndConn_ToGirt', ['Bolted','Welded'], 'Attachment to girt:'))


    def setback(self, Class, frame):
        f1 = Frame(frame)
        c1 = Column(f1)
        c2 = Column(f1)
        c2.label_width = 9
        setattr(self,'clearance_type',Radio(c1,'_clearance_type',['Field clearance','Input minus dimension','Automatic minus dimension']))
        getattr(self,'clearance_type').vertical = True
        setattr(self,'clearance_input',Entry(c2,'_clearance_input',DimensionStyled()))
        c2.Pack(side='right', pady=25)

        f2 = Frame(frame)
        c1_1 = Column(f2)
        c2_2 = Column(f2)
        c2_2.label_width = 9
        setattr(self,'setback_type',Radio(c1_1,'_setback_type',['Connection setback','Input material setback','Automatic material setback']))
        getattr(self,'setback_type').vertical = True
        setattr(self,'setback_input',Entry(c2_2,'_setback_input',DimensionStyled()))
        c2_2.Pack(side='right', pady=25)
        
        self.setback_input.DisableIf('_setback_type == 2',[getattr(self,'setback_type')])
        self.setback_input.EnableIf('_setback_type != 2',[getattr(self,'setback_type')])
        self.clearance_input.DisableIf('_clearance_type == 2',[getattr(self,'clearance_type')])
        self.clearance_input.EnableIf('_clearance_type != 2',[getattr(self,'clearance_type')])

    def SetToTrue(self):
        return lambda evt: getattr(self,'process').Set(True)

    def EndConn_bolts_leaf(self, end, frame):
        Label(frame, 'To col')
        setattr(self,'EndConn_ToColBoltDiameter',LockableCombobox(frame,'lock_EndConn_ToColBoltDiameter','EndConn_ToColBoltDiameter',avail_bolts_with_units(),'Bolt diameter:'))
        Label(frame, 'To girt')
        setattr(self,'EndConn_ToColGirtDiameter',LockableCombobox(frame,'lock_EndConn_ToGirtBoltDiameter','EndConn_ToGirtBoltDiameter',avail_bolts_with_units(),'Bolt diameter:'))

    def EndConn_welds_leaf(self, end, frame):
        Label(frame, 'To col')
        setattr(self,'EndConn_ToColWeldSize', LockableEntry(frame,'lock_EndConn_ToColWeldSize','EndConn_ToColWeldSize',DimensionStyled(),'Weld size:'))
        Label(frame, 'To girt')
        setattr(self,'EndConn_ToColWeldSize',LockableEntry(frame,'lock_EndConn_ToColWeldSize','EndConn_ToColWeldSize',DimensionStyled(),'Weld size:'))

    def EndConn_angle_leaf(self, end, frame):
        setattr(self, 'EndConn_AngleLLV', Combobox(frame, 'EndConn_AngleLLV', ['Hz.', 'Vt.'], 'Long leg:'))
        setattr(self, 'EndConn_AngleLeftLength', Entry(frame, 'EndConn_AngleLeftLength', DimensionStyled(), 'Left length:'))
        setattr(self, 'EndConn_AngleRightLength', Entry(frame, 'EndConn_AngleRightLength', DimensionStyled(), 'Right length:'))

    def EndConn_erection_pl_leaf(self, end, frame):
        frame.label_width = default_label_width
        setattr(self, 'ErectionPlate_Label',Label(frame,'No Erection Plate Material Will be added.\nPlease change Connection Type to \'Erection Plate\''))
        setattr(self, 'EndConn_Member', LockableEntry(frame, 'lock_EndConn_Member', 'EndConn_Member', int, 'Connecting Member'))
        setattr(self, 'ErectionPlate_Height', LockableEntry(frame, 'lock_ErectionPlate_Height', 'ErectionPlate_Height', DimensionStyled(), 'Height:'))
        setattr(self, 'ErectionPlate_Width', Entry(frame, 'ErectionPlate_Width', DimensionStyled(), 'Width:'))
        setattr(self, 'ErectionPlate_Thick', Entry(frame, 'ErectionPlate_Thick', DimensionStyled(), 'Thickness:'))
        setattr(self, 'ErectionPlate_WidClr', LockableEntry(frame,'lock_ErectionPlate_WidClr','ErectionPlate_WidClr', DimensionStyled(), 'Width clr:'))
        setattr(self, 'ErectionPlate_LenClr', LockableEntry(frame,'lock_ErectionPlate_LenClr','ErectionPlate_LenClr', DimensionStyled(), 'Length clr:'))
        setattr(self, 'ErectionPlate_ExtFlush', Combobox(frame, 'ErectionPlate_ExtFlush', ['Flush', 'Extended'], 'Btm Extension:'))
        setattr(self, 'ErectionPlate_Extend', Entry(frame, 'ErectionPlate_Extend', DimensionStyled(), 'Ext dim:'))
        setattr(self, 'ErectionPlate_WeldSize', Entry(frame, 'ErectionPlate_WeldSize', DimensionStyled(), 'Weld size:'))
        setattr(self, 'ErectionPlate_WeldType', Combobox(frame, 'ErectionPlate_WeldType', ['Fillet',], 'Weld type:'))

    def end_prep_leaf(self, Class, frame):
        frame.label_width = default_label_width
        atts = [
            'CutType_',
            'WebCutAngle_',
            'FlangeCutAngle_',
            ]

        setattr(self,'CutType_',Combobox(frame,'CutType_',['Standard Cut', 'Square Cut', 'Bevel Cut', 'Mill Cut'],'End-cut type:'))
        setattr(self,'WebCutAngle_',FloatEntry(frame,'WebCutAngle_','Web cut angle:'))
        setattr(self,'FlangeCutAngle_',FloatEntry(frame,'FlangeCutAngle_','Flange cut angle:'))
        
    def op_settings_leaf(self,Class, frame):#STANDALONE
        frame.label_width = default_label_width
        atts = [
            'TopOperationType_End',
            'TopLength_',
            'TopCope_',
            'TopCopeRadius_',
            'TopWeb_',
            'TopLengthNS_',
            'TopLengthFS_',
            'TopFlangeWidth_',
            'TopWidth_',
            'TopReentRadius_',
            'TopGrooveAngle_',
            'TopNotchOffset_',
            'TopNotchRadius_',
            'BottomOperationType_End',
            'BottomLength_',
            'BottomCope_',
            'BottomCopeRadius_',
            'BottomGrooveAngle_',
            'BottomWeb_',
            'BottomLengthNS_',
            'BottomLengthFS_',
            'BottomFlangeWidth_',
            'BottomWidth_',
            'BottomReentRadius_',
            'BottomNotchOffset_',
            'BottomNotchRadius_',
            '_EndCutAngle',
            'WebCut_End',
            'FlangeCut_End',
        ]

        setattr(self,'TopOperationType_End',LockableCombobox(frame,'lock_TopOperationType_End',
                                                             'TopOperationType_End_str',['None',
                                                                                     'Cope plain',
                                                                                     'Cope shop weld',
                                                                                     'Cope field weld',
                                                                                     'Cut flange width',
                                                                                     'Cut flange flush',
                                                                                     'Clip flange',
                                                                                     'Notch top',
                                                                                     'Notch near side'],'Top Operation:'))
        
        setattr(self,'TopLength_',LockableEntry(frame, 'lock_TopLength_', 'TopLength_',DimensionStyled(),'Length:'))
        setattr(self,'TopCope_',LockableEntry(frame, 'lock_TopCope_', 'TopCope_',DimensionStyled(),'Depth:'))
        setattr(self,'TopCopeRadius_',LockableEntry(frame,'lock_TopCopeRadius_','TopCopeRadius_',DimensionStyled(),'Radius:'))
        setattr(self,'TopWeb_',LockableEntry(frame,'lock_TopWeb_','TopWeb_',DimensionStyled(),'Web:'))
        setattr(self,'TopLengthNS_',LockableEntry(frame,'lock_TopLengthNS_','TopLengthNS_',DimensionStyled(),'Length NS:'))
        setattr(self,'TopLengthFS_',LockableEntry(frame,'lock_TopLengthFS_','TopLengthFS_',DimensionStyled(),'Length FS:'))
        setattr(self,'TopFlangeWidth_',LockableEntry(frame,'lock_TopFlangeWidth_','TopFlangeWidth_',DimensionStyled(),'Flange Width:'))
        setattr(self,'TopWidth_',LockableEntry(frame,'lock_TopWidth_','TopWidth_',DimensionStyled(),'Width:'))
        setattr(self,'TopReentRadius_',LockableEntry(frame,'lock_TopReentRadius_','TopReentRadius_',DimensionStyled(),'Radius:'))
        setattr(self,'TopGrooveAngle_',LockableEntry(frame,'lock_TopGrooveAngle_','TopGrooveAngle_',int,'Groove angle:'))
        setattr(self,'TopNotchOffset_',LockableEntry(frame,'lock_TopNotchOffset_','TopNotchOffset_',DimensionStyled(), 'Notch Offset:'))
        setattr(self,'TopNotchRadius_',LockableEntry(frame,'lock_TopNotchOffset_','TopNotchRadius_',DimensionStyled(), 'Notch Radius:'))
        
        setattr(self,'BottomOperationType_End',LockableCombobox(frame,'lock_BottomOperationType_End',
                                                                'BottomOperationType_End_str',['None',
                                                                                           'Cope plain',
                                                                                           'Cope shop weld',
                                                                                           'Cope field weld',
                                                                                           'Cut flange width',
                                                                                           'Cut flange flush',
                                                                                           'Clip flange',
                                                                                           'Notch bottom',
                                                                                           'Notch far side'],'Bottom Operation:'))
        setattr(self,'BottomLength_',LockableEntry(frame,'lock_BottomLength_','BottomLength_',DimensionStyled(),'Length:'))
        setattr(self,'BottomCope_',LockableEntry(frame,'lock_BottomCope_','BottomCope_',DimensionStyled(),'Depth:'))
        setattr(self,'BottomCopeRadius_',LockableEntry(frame,'lock_BottomCopeRadius_','BottomCopeRadius_',DimensionStyled(),'Radius:'))
        setattr(self,'BottomWeb_',LockableEntry(frame,'lock_BottomWeb_','BottomWeb_',DimensionStyled(),'Web:'))
        setattr(self,'BottomLengthNS_',LockableEntry(frame,'lock_BottomLengthNS_','BottomLengthNS_',DimensionStyled(),'Length NS:'))
        setattr(self,'BottomLengthFS_',LockableEntry(frame,'lock_BottomLengthFS_','BottomLengthFS_',DimensionStyled(),'Length FS:'))
        setattr(self,'BottomFlangeWidth_',LockableEntry(frame,'lock_BottomFlangeWidth_','BottomFlangeWidth_',DimensionStyled(),'Flange Width:'))
        setattr(self,'BottomWidth_',LockableEntry(frame,'lock_BottomWidth_','BottomWidth_',DimensionStyled(),'Width:'))
        setattr(self,'BottomReentRadius_',LockableEntry(frame,'lock_BottomReentRadius_','BottomReentRadius_',DimensionStyled(),'Radius:'))
        setattr(self,'BottomGrooveAngle_',LockableEntry(frame,'lock_BottomGrooveAngle_','BottomGrooveAngle_',int,'Groove angle:'))
        setattr(self,'BottomNotchOffset_',LockableEntry(frame,'lock_BottomNotchOffset_','BottomNotchOffset_',DimensionStyled(), 'Notch Offset:'))
        setattr(self,'BottomNotchRadius_',LockableEntry(frame,'lock_BottomNotchRadius_','BottomNotchRadius_',DimensionStyled(), 'Notch Radius:'))

        setattr(self,'_EndCutAngle',Combobox(frame,'_EndCutAngle',["Standard Cut", "Square Cut", "Bevel Cut", "Mill Cut"],'Cut Angle:'))
        setattr(self,'WebCut_End',Entry(frame,'WebCut_End',DimensionStyled(),'Web Cut:'))
        setattr(self,'FlangeCut_End',Entry(frame,'FlangeCut_End',DimensionStyled(),'Flange Cut:'))
        getattr(self,'TopOperationType_End')._LockableCombobox__Combobox.AddRule(Always,getattr(self,'_pack_connOperation')( atts))
        getattr(self,'BottomOperationType_End')._LockableCombobox__Combobox.AddRule(Always,getattr(self,'_pack_connOperation')( atts))

    def ClosurePlate(self, end, frame):
        frame.label_width = default_label_width
        setattr(self,'ClosurePlateType',Combobox(frame,'ClosurePlateType',['None','Capped','Nested'],'Type:'))
        setattr(self,'ClosurePlThickness',LockableEntry(frame,'lock_ClosurePlThickness','ClosurePlThickness',DimensionStyled(),'Thickness:'))
        setattr(self,'ClosurePlHeight',LockableEntry(frame,'lock_ClosurePlHeight','ClosurePlHeight',DimensionStyled(),'Height:'))
        setattr(self,'ClosurePlLength',LockableEntry(frame,'lock_ClosurePlLength','ClosurePlLength',DimensionStyled(),'Length:'))
        setattr(self,'ClosurePlClip',LockableEntry(frame,'lock_ClosurePlClip','ClosurePlClip',DimensionStyled(),'Clip:'))
        setattr(self,'ClosurePlXOffset',Entry(frame,'ClosurePlXOffset',DimensionStyled(),'X Offset:'))
        setattr(self,'ClosurePlGrade',Combobox(frame,'ClosurePlGrade',['A572-50'],'Grade:'))
        setattr(self,'ClosurePlSurfaceFinish',Combobox(frame,'ClosurePlSurfaceFinish',['Red oxide'],'Surface Finish:'))
        setattr(self,'ClosurePlAddWeld',Checkbox(frame,'ClosurePlAddWeld','Add Weld'))
        setattr(self,'ClosurePlWeldSize',Entry(frame,'ClosurePlWeldSize',DimensionStyled(),'Weld Size:'))
        getattr(self,'ClosurePlateType').AddRule(Always,getattr(self,'_pack_ClosurePlate')())

    def EndPlMaterial(self,end, frame):
        frame.label_width = default_label_width
        j = job.Job()
        setattr(self,'EndPl_Label',Label(frame,'No End Plate Material Will be added.\nPlease change Connection Type to \'End Plate\' or \'End Plate Plus Shear\''))
        setattr(self,'EndPl_TopOfPlate',LockableEntry(frame,'lock_EndPl_TopOfPlate','EndPl_TopOfPlate_flt',DimensionStyled(),'A)Top of plate:'))
        setattr(self,'EndPl_PlateDepth',LockableEntry(frame,'lock_EndPl_PlateDepth','EndPl_PlateDepth_flt',DimensionStyled(),'B)Plate depth:'))
        setattr(self,'EndPl_PlateWidthNS',LockableEntry(frame,'lock_EndPl_PlateWidthNS','EndPl_PlateWidthNS',DimensionStyled(),'C)Plate width NS:'))
        setattr(self,'EndPl_PlateWidthFS',LockableEntry(frame,'lock_EndPl_PlateWidthFS','EndPl_PlateWidthFS',DimensionStyled(),'D)Plate width FS:'))
        setattr(self,'EndPl_PlateThickness',LockableEntry(frame,'lock_EndPl_PlateThickness','EndPl_PlateThickness',DimensionStyled(),'Plate thickness:'))
        setattr(self,'EndPl_AddNS',Combobox(frame,'EndPl_AddNS',['Hole(s) Only', 'Bolted','Anchor','None'],'Attach NS:'))
        setattr(self,'EndPl_BoltLengthNS',Entry(frame,'EndPl_BoltLengthNS',DimensionStyled(),'Bolt Lenght NS:'))
        setattr(self,'EndPl_AddGripNS',Entry(frame,'EndPl_AddGripNS',DimensionStyled(),'Additional Grip NS:'))
        setattr(self,'EndPl_AddFS',Combobox(frame,'EndPl_AddFS',['Hole(s) Only', 'Bolted','Anchor','None'],'Attach FS:'))
        setattr(self,'EndPl_BoltLengthFS',Entry(frame,'EndPl_BoltLengthFS',DimensionStyled(),'Bolt Lenght FS:'))
        setattr(self,'EndPl_AddGripFS',Entry(frame,'EndPl_AddGripFS',DimensionStyled(),'Additional Grip FS:'))
        setattr(self,'EndPl_BoltType',Combobox(frame,'EndPl_BoltType',j.bolt_sched(),'Bolt Type:'))
        setattr(self,'EndPl_BoltDiameter',LockableCombobox(frame,'lock_EndPl_BoltDiameter','EndPl_BoltDiameter',avail_bolts_with_units(),'Bolt diameter:'))
        setattr(self,'EndPl_HoleType',LockableCombobox(frame,'lock_EndPl_HoleType','EndPl_HoleType',['Standard Round','Short Slot','Long Slot'],'Hole type:'))#FIND CUSTOM SLOTS
        setattr(self,'EndPl_SlotLength',LockableEntry(frame,'lock_EndPl_SlotLength','EndPl_SlotLength',DimensionStyled(),'Slot Lenght:'))
        setattr(self,'EndPl_SlotRotation',LockableEntry(frame,'lock_EndPl_SlotRotation','EndPl_SlotRotation',float,'Slot Rotation:'))
        setattr(self,'EndPl_WasherPlateLenghtNS',LockableEntry(frame,'lock_EndPl_WasherPlateLenghtNS','EndPl_WasherPlateLenghtNS',DimensionStyled(),'Washer Plate Lenght NS:'))
        setattr(self,'EndPl_WasherPlateLenghtFS',LockableEntry(frame,'lock_EndPl_WasherPlateLenghtFS','EndPl_WasherPlateLenghtFS',DimensionStyled(),'Washer Plate Lenght FS:'))
        setattr(self,'EndPl_WasherPlateWidthNS',LockableEntry(frame,'lock_EndPl_WasherPlateWidthNS','EndPl_WasherPlateWidthNS',DimensionStyled(),'Washer Plate Width NS:'))
        setattr(self,'EndPl_WasherPlateWidthFS',LockableEntry(frame,'lock_EndPl_WasherPlateWidthFS','EndPl_WasherPlateWidthFS',DimensionStyled(),'Washer Plate Width FS:'))
        setattr(self,'EndPl_WasherPlateThicknessNS',LockableEntry(frame,'lock_EndPl_WasherPlateThicknessNS','EndPl_WasherPlateThicknessNS',DimensionStyled(),'Washer Plate Thickness NS:'))
        setattr(self,'EndPl_WasherPlateThicknessFS',LockableEntry(frame,'lock_EndPl_WasherPlateThicknessFS','EndPl_WasherPlateThicknessFS',DimensionStyled(),'Washer Plate Thickness FS:'))
        setattr(self,'EndPl_Rows',LockableEntry(frame,'lock_EndPl_Rows','EndPl_Rows',int,'E) Rows:'))
        setattr(self,'EndPl_Vt2FrstHole',LockableEntry(frame,'lock_EndPl_Vt2FrstHole','EndPl_Vt2FrstHole_flt',DimensionStyled(),'F)Vertical to 1st hole:'))
        setattr(self,'EndPl_VtHoleSpacing',LockableEntry(frame,'lock_EndPl_VtHoleSpacing','EndPl_VtHoleSpacing_flt',DimensionStyled(),'G)Vertical hole spacing:'))
        setattr(self,'EndPl_VtEdgeDistance',LockableEntry(frame,'lock_EndPl_VtEdgeDistance','EndPl_VtEdgeDistance_flt',DimensionStyled(),'H)Vertical edge distance:'))
        setattr(self,'EndPl_BottomEdgeDistance',LockableEntry(frame,'lock_EndPl_BottomEdgeDistance','EndPl_BottomEdgeDistance_flt',DimensionStyled(),'I)Bottom edge distance:'))
        setattr(self,'EndPl_ColumnsNS',LockableEntry(frame,'lock_EndPl_ColumnsNS','EndPl_ColumnsNS',int,'J) NS Columns:'))
        setattr(self,'EndPl_ColumnsFS',LockableEntry(frame,'lock_EndPl_ColumnsFS','EndPl_ColumnsFS',int,'J) FS Columns:'))
        setattr(self,'EndPl_GageNS',LockableEntry(frame,'lock_EndPl_GageNS','EndPl_GageNS',DimensionStyled(),'K)Gage NS:'))
        setattr(self,'EndPl_GageFS',LockableEntry(frame,'lock_EndPl_GageFS','EndPl_GageFS',DimensionStyled(),'L)Gage FS:'))
        setattr(self,'EndPl_HzHoleSpacing',LockableEntry(frame,'lock_EndPl_HzHoleSpacing','EndPl_HzHoleSpacing',DimensionStyled(),'M)Horizontal hole spacing:'))
        setattr(self,'EndPl_HzEdgeDistNS',LockableEntry(frame,'lock_EndPl_HzEdgeDistNS','EndPl_HzEdgeDistNS_flt',DimensionStyled(),'N)Horizontal edge distance NS:'))
        setattr(self,'EndPl_HzEdgeDistFS',LockableEntry(frame,'lock_EndPl_HzEdgeDistFS','EndPl_HzEdgeDistFS_flt',DimensionStyled(),'O)Horizontal edge distance FS:'))
        setattr(self,'EndPl_WeldSize',LockableEntry(frame,'lock_EndPl_WeldSize','EndPl_WeldSize',DimensionStyled(),'P)Weld Size:'))

        getattr(self,'EndPl_BoltLengthNS').DisableIf("EndPl_AddNS not in \'Anchor\'",[getattr(self,'EndPl_AddNS')])
        getattr(self,'EndPl_AddGripNS').DisableIf("EndPl_AddNS in \'Anchor\'",[getattr(self,'EndPl_AddNS')])
        getattr(self,'EndPl_BoltLengthNS').EnableIf("EndPl_AddNS in \'Anchor\'",[getattr(self,'EndPl_AddNS')])
        getattr(self,'EndPl_AddGripNS').EnableIf("EndPl_AddNS not in \'Anchor\'",[getattr(self,'EndPl_AddNS')])

        getattr(self,'EndPl_BoltLengthFS').DisableIf("EndPl_AddFS not in \'Anchor\'",[getattr(self,'EndPl_AddFS')])
        getattr(self,'EndPl_AddGripFS').DisableIf("EndPl_AddFS in \'Anchor\'",[getattr(self,'EndPl_AddFS')])
        getattr(self,'EndPl_BoltLengthFS').EnableIf("EndPl_AddFS in \'Anchor\'",[getattr(self,'EndPl_AddFS')])
        getattr(self,'EndPl_AddGripFS').EnableIf("EndPl_AddFS not in \'Anchor\'",[getattr(self,'EndPl_AddFS')])

    def ShearMaterial(self,end, frame):
        frame.label_width = default_label_width
        setattr(self,'Shear_Label',Label(frame,'No Shear Material Will be added.\nPlease change Connection Type to \'Shear\' or \'End Plate Plus Shear\''))
        setattr(self,'Shear_NSAttachToSuppMem',Checkbox(frame,'Shear_NSAttachToSuppMem','Attach NS to supporting member'))
        setattr(self,'Shear_NSSuppMem',LockableEntry(frame,'lock_Shear_NSSuppMem','Shear_NSSuppMem',int,'NS Supporting Member Number:'))
        setattr(self,'Shear_FSAttachToSuppMem',Checkbox(frame,'Shear_FSAttachToSuppMem','Attach FS to supporting member'))
        setattr(self,'Shear_FSSuppMem',LockableEntry(frame,'lock_Shear_FSSuppMem','Shear_FSSuppMem',int,'FS Supporting Member Number:'))
        setattr(self,'Shear_ConnectTo',Combobox(frame,'Shear_ConnectTo',['Flange','Web'],'Connect to:'))
        setattr(self,'Shear_Tolerance',LockableEntry(frame,'lock_Shear_Tolerance','Shear_Tolerance',DimensionStyled(),'Shear Tolerance:'))
        setattr(self,'Shear_TopOfPlate',LockableEntry(frame,'lock_Shear_TopOfPlate','Shear_TopOfPlate',DimensionStyled(),'A) Top of plate:'))
        setattr(self,'Shear_PlateLength',LockableEntry(frame,'lock_Shear_PlateLength','Shear_PlateLength',DimensionStyled(),'B) Plate length:'))
        #setattr(self,'Shear_PlateWidth',LockableEntry(frame,'lock_Shear_PlateWidth','Shear_PlateWidth',DimensionStyled(),'C) Plate width:'))
        setattr(self,'Shear_PlateThickness',LockableEntry(frame,'lock_Shear_PlateThickness','Shear_PlateThickness',DimensionStyled(),'Plate Thickness:'))
        setattr(self,'Shear_BoltDiameter',LockableCombobox(frame,'lock_Shear_BoltDiameter','Shear_BoltDiameter',avail_bolts_with_units(),'Bolt diameter:'))
        setattr(self,'Shear_HoleType',LockableCombobox(frame,'lock_Shear_HoleType','Shear_HoleType',['Standard Round','Short Slot','Long Slot'],'Hole type:'))
        setattr(self,'Shear_SlotOnMember',Checkbox(frame,'Shear_SlotOnMember','slot on member'))
        setattr(self,'Shear_SlotLength',LockableEntry(frame,'lock_Shear_SlotLength','Shear_SlotLength',DimensionStyled(),'Slot length:'))
        setattr(self,'Shear_SlotRotation',LockableEntry(frame,'lock_Shear_SlotRotation','Shear_SlotRotation',float,'Slot rotation:'))
        setattr(self,'Shear_WasherPlateLenght',LockableEntry(frame,'lock_Shear_WasherPlateLenght','Shear_WasherPlateLenght',DimensionStyled(),'Washer Plate Lenght:'))
        setattr(self,'Shear_WasherPlateWidth',LockableEntry(frame,'lock_Shear_WasherPlateWidth','Shear_WasherPlateWidth',DimensionStyled(),'Washer Plate Width:'))
        setattr(self,'Shear_WasherPlateThickness',LockableEntry(frame,'lock_Shear_WasherPlateThickness','Shear_WasherPlateThickness',DimensionStyled(),'Washer Plate Thickness:'))
        setattr(self,'Shear_Rows',LockableEntry(frame,'lock_Shear_Rows','Shear_Rows',int,'D) Rows:'))
        setattr(self,'Shear_Vt2FrstHole',LockableEntry(frame,'lock_Shear_Vt2FrstHole','Shear_Vt2FrstHole',DimensionStyled(),'E) Vertical to 1st hole:'))
        setattr(self,'Shear_VtHoleSpacing',LockableEntry(frame,'lock_Shear_VtHoleSpacing','Shear_VtHoleSpacing_flt',DimensionStyled(),'F) Vertical hole spacing:'))
        setattr(self,'Shear_VtEdgeDistance',LockableEntry(frame,'lock_Shear_VtEdgeDistance','Shear_VtEdgeDistance',DimensionStyled(),'G) Vertical edge distance:'))
        setattr(self,'Shear_Columns',LockableEntry(frame,'lock_Shear_Columns','Shear_Columns',int,'H) Columns:'))
        setattr(self,'Shear_MemEdgeDist',LockableEntry(frame,'lock_Shear_MemEdgeDist','Shear_MemEdgeDist',DimensionStyled(),'I) Member edge distance:'))
        setattr(self,'Shear_HzHoleSpacing',LockableEntry(frame,'lock_Shear_HzHoleSpacing','Shear_HzHoleSpacing_flt',DimensionStyled(),'J) Horizontal hole spacing:'))
        setattr(self,'Shear_HzEdgeDistance',LockableEntry(frame,'lock_Shear_HzEdgeDistance','Shear_HzEdgeDistance',DimensionStyled(),'K) Horizontal edge distance:'))
        setattr(self,'Shear_NSPrimaryWeldType',LockableCombobox(frame,'lock_Shear_NSPrimaryWeldType','Shear_NSPrimaryWeldType',['None','Fillet'],'NS primary weld type:'))
        setattr(self,'Shear_NSPrimaryWeldSize',LockableEntry(frame,'lock_Shear_NSPrimaryWeldSize','Shear_NSPrimaryWeldSize',DimensionStyled(),'NS primary weld size:'))
        setattr(self,'Shear_FSPrimaryWeldType',LockableCombobox(frame,'lock_Shear_FSPrimaryWeldType','Shear_FSPrimaryWeldType',['None','Fillet'],'FS primary weld type:'))
        setattr(self,'Shear_FSPrimaryWeldSize',LockableEntry(frame,'lock_Shear_FSPrimaryWeldSize','Shear_FSPrimaryWeldSize',DimensionStyled(),'FS primary weld size:'))
        #setattr(self,'Shear_SecondaryWeldType',LockableCombobox(frame,'lock_Shear_SecondaryWeldType','Shear_SecondaryWeldType',['None','Double Fillet','Single Fillet'],'Secondary weld type:'))
        #setattr(self,'Shear_SecondaryWeldSize',LockableEntry(frame,'lock_Shear_SecondaryWeldSize','Shear_SecondaryWeldSize',DimensionStyled(),'Secondary weld size:'))


        if not self.MultiEdit:
            atts = { 
            'Erection Plate':['Shear_Label','EndPl_Label','ErectionPlate_Height','ErectionPlate_Width','ErectionPlate_Thick','ErectionPlate_WidClr','ErectionPlate_LenClr','ErectionPlate_ExtFlush','ErectionPlate_Extend','ErectionPlate_WeldSize','ErectionPlate_WeldType'],
            'End Plate':['ErectionPlate_Label','Shear_Label','EndPl_Label','EndPl_TopOfPlate','EndPl_PlateDepth','EndPl_PlateWidthNS','EndPl_PlateWidthFS','EndPl_PlateThickness','EndPl_AddNS','EndPl_BoltLengthNS','EndPl_AddGripNS','EndPl_AddFS','EndPl_BoltLengthFS','EndPl_AddGripFS','EndPl_BoltType','EndPl_BoltDiameter','EndPl_HoleType','EndPl_SlotLength','EndPl_SlotRotation','EndPl_WasherPlateLenghtNS','EndPl_WasherPlateLenghtFS','EndPl_WasherPlateWidthNS','EndPl_WasherPlateWidthFS','EndPl_WasherPlateThicknessNS','EndPl_WasherPlateThicknessFS','EndPl_Rows','EndPl_Vt2FrstHole','EndPl_VtHoleSpacing','EndPl_VtEdgeDistance','EndPl_BottomEdgeDistance','EndPl_ColumnsNS','EndPl_ColumnsFS','EndPl_GageNS','EndPl_GageFS','EndPl_HzHoleSpacing','EndPl_HzEdgeDistNS','EndPl_HzEdgeDistFS','EndPl_WeldSize'],            'Shear':['EndPl_Label','Shear_NSAttachToSuppMem','Shear_NSSuppMem','Shear_FSAttachToSuppMem','Shear_FSSuppMem','Shear_ConnectTo','Shear_TopOfPlate','Shear_PlateLength','Shear_PlateThickness','Shear_BoltDiameter','Shear_HoleType','Shear_SlotOnMember','Shear_SlotLength','Shear_SlotRotation','Shear_WasherPlateLenght','Shear_WasherPlateWidth','Shear_WasherPlateThickness','Shear_Rows','Shear_Vt2FrstHole','Shear_VtHoleSpacing','Shear_VtEdgeDistance','Shear_Columns','Shear_MemEdgeDist','Shear_HzHoleSpacing','Shear_HzEdgeDistance','Shear_NSPrimaryWeldType','Shear_NSPrimaryWeldSize','Shear_FSPrimaryWeldType','Shear_FSPrimaryWeldSize'],
            'End Plate Plus Shear':['ErectionPlate_Label','Shear_ConnectTo','Shear_TopOfPlate','Shear_PlateLength','Shear_PlateThickness','Shear_BoltDiameter','Shear_HoleType','Shear_SlotOnMember','Shear_SlotLength','Shear_SlotRotation','Shear_WasherPlateLenght','Shear_WasherPlateWidth','Shear_WasherPlateThickness','Shear_Rows','Shear_Vt2FrstHole','Shear_VtHoleSpacing','Shear_VtEdgeDistance','Shear_Columns','Shear_MemEdgeDist','Shear_HzHoleSpacing','Shear_HzEdgeDistance','Shear_NSPrimaryWeldType','Shear_NSPrimaryWeldSize','Shear_FSPrimaryWeldType','Shear_FSPrimaryWeldSize',
            'EndPl_TopOfPlate','EndPl_PlateDepth','EndPl_PlateWidthNS','EndPl_PlateWidthFS','EndPl_PlateThickness','EndPl_AddNS','EndPl_BoltLengthNS','EndPl_AddGripNS','EndPl_AddFS','EndPl_BoltLengthFS','EndPl_AddGripFS','EndPl_BoltType','EndPl_BoltDiameter','EndPl_HoleType','EndPl_SlotLength','EndPl_SlotRotation','EndPl_WasherPlateLenghtNS','EndPl_WasherPlateLenghtFS','EndPl_WasherPlateWidthNS','EndPl_WasherPlateWidthFS','EndPl_WasherPlateThicknessNS','EndPl_WasherPlateThicknessFS','EndPl_Rows','EndPl_Vt2FrstHole','EndPl_VtHoleSpacing','EndPl_VtEdgeDistance','EndPl_BottomEdgeDistance','EndPl_ColumnsNS','EndPl_ColumnsFS','EndPl_GageNS','EndPl_GageFS','EndPl_HzHoleSpacing','EndPl_HzEdgeDistNS','EndPl_HzEdgeDistFS','EndPl_WeldSize'],
            'Shear':['ErectionPlate_Label','EndPl_Label','Shear_NSAttachToSuppMem','Shear_NSSuppMem','Shear_FSAttachToSuppMem','Shear_FSSuppMem','Shear_ConnectTo','Shear_Tolerance','Shear_TopOfPlate','Shear_PlateLength','Shear_PlateThickness','Shear_BoltDiameter','Shear_HoleType','Shear_SlotOnMember','Shear_SlotLength','Shear_SlotRotation','Shear_WasherPlateLenght','Shear_WasherPlateWidth','Shear_WasherPlateThickness','Shear_Rows','Shear_Vt2FrstHole','Shear_VtHoleSpacing','Shear_VtEdgeDistance','Shear_Columns','Shear_MemEdgeDist','Shear_HzHoleSpacing','Shear_HzEdgeDistance','Shear_NSPrimaryWeldType','Shear_NSPrimaryWeldSize','Shear_FSPrimaryWeldType','Shear_FSPrimaryWeldSize'],
            'Plain end':['ErectionPlate_Label','Shear_Label','EndPl_Label'],
            }
            getattr(self,'EndPl_SlotLength')._LockableEntry__Entry.DisableIf('\'Long\' not in EndPl_HoleType',[getattr(self,'EndPl_HoleType')._LockableCombobox__Combobox])
            getattr(self,'EndPl_SlotLength')._LockableEntry__Entry.EnableIf('\'Long\' in EndPl_HoleType',[getattr(self,'EndPl_HoleType')._LockableCombobox__Combobox])
            getattr(self,'Connection').AddRule(Always,getattr(self,'_pack_ConnectionMaterial')(atts))
            getattr(self,'Shear_SlotOnMember').AddRule(Changed,getattr(self,'_pack_ConnectionMaterial')(atts))
            getattr(self,'Shear_HoleType')._LockableCombobox__Combobox.AddRule(Changed,getattr(self,'_pack_ConnectionMaterial')(atts))
            #getattr(self,'ClosurePlateType').DisableIf('Connection in \'End Plate\'',[getattr(self,'Connection')])
            #getattr(self,'ClosurePlateType').EnableIf('Connection not in \'End Plate\'',[getattr(self,'Connection')])
            getattr(self,'Connection').AddRule(Always,getattr(self,'_set_ClosurePlateType')())
            self.ErectionPlate_WidClr._LockableEntry__Lock.AddRule(Changed,self.set_ErectionPlate_WidClr)
            self.ErectionPlate_WeldSize.AddRule(Changed,self.set_ErectionPlate_WidClr)
            self.ErectionPlate_LenClr._LockableEntry__Lock.AddRule(Changed,self.set_ErectionPlate_LenClr)
            self.EndPl_Vt2FrstHole._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_Vt2FrstHole)
            self.EndPl_VtHoleSpacing._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_VtHoleSpacing)
            self.EndPl_VtEdgeDistance._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_VtEdgeDistance)
            self.EndPl_BoltDiameter._LockableCombobox__Combobox.AddRule(Changed,self.set_EndPl_VtEdgeDistance)
            self.EndPl_HzHoleSpacing._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_HzHoleSpacing)
            self.EndPl_TopOfPlate._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_TopOfPlate)
            self.EndPl_Vt2FrstHole._LockableEntry__Entry.AddRule(Changed,self.set_EndPl_TopOfPlate)
            self.EndPl_VtEdgeDistance._LockableEntry__Entry.AddRule(Changed,self.set_EndPl_TopOfPlate)
            self.EndPl_BottomEdgeDistance._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_BottomEdgeDistance)
            self.EndPl_BoltDiameter._LockableCombobox__Combobox.AddRule(Changed,self.set_EndPl_BottomEdgeDistance)
            self.EndPl_PlateDepth._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_PlateDepth)
            self.EndPl_VtEdgeDistance._LockableEntry__Entry.AddRule(Changed,self.set_EndPl_PlateDepth)
            self.EndPl_BottomEdgeDistance._LockableEntry__Entry.AddRule(Changed,self.set_EndPl_PlateDepth)
            self.EndPl_VtHoleSpacing._LockableEntry__Entry.AddRule(Changed,self.set_EndPl_PlateDepth)
            self.EndPl_Rows._LockableEntry__Entry.AddRule(Changed,self.set_EndPl_PlateDepth)
            self.EndPl_BoltDiameter._LockableCombobox__Combobox.AddRule(Changed,self.set_EndPl_PlateDepth)

            self.EndPl_HzEdgeDistFS._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_HzEdgeDistFS)
            self.EndPl_BoltDiameter._LockableCombobox__Combobox.AddRule(Changed,self.set_EndPl_HzEdgeDistFS)
            self.EndPl_HzEdgeDistNS._LockableEntry__Lock.AddRule(Changed,self.set_EndPl_HzEdgeDistNS)
            self.EndPl_BoltDiameter._LockableCombobox__Combobox.AddRule(Changed,self.set_EndPl_HzEdgeDistNS)
        
#TODO:
#get diagram in UI 
    def set_ErectionPlate_WidClr(self,evt):
        if not self.ErectionPlate_WidClr._LockableEntry__Lock.Get():
            self.ErectionPlate_WidClr._LockableEntry__Entry.Set(self.ErectionPlate_WeldSize.Get())

    def set_ErectionPlate_LenClr(self,evt):
        if not self.ErectionPlate_LenClr._LockableEntry__Lock.Get():
            self.ErectionPlate_LenClr._LockableEntry__Entry.Set(0.5)
  
    def set_EndPl_TopOfPlate(self, evt):
        if not self.EndPl_TopOfPlate._LockableEntry__Lock.Get():
            self.EndPl_TopOfPlate._LockableEntry__Entry.Set( self.EndPl_Vt2FrstHole._LockableEntry__Entry.Get() - self.EndPl_VtEdgeDistance._LockableEntry__Entry.Get())
    
    def set_EndPl_PlateDepth(self, evt):
        if not self.EndPl_PlateDepth._LockableEntry__Lock.Get():
            self.EndPl_PlateDepth._LockableEntry__Entry.Set(float(self.EndPl_VtEdgeDistance._LockableEntry__Entry.Get()) + float(self.EndPl_BottomEdgeDistance._LockableEntry__Entry.Get()) + (float(self.EndPl_VtHoleSpacing._LockableEntry__Entry.Get()) * (float(self.EndPl_Rows._LockableEntry__Entry.Get()) - 1)))
    
    def set_EndPl_HzEdgeDistNS(self,evt):
        if not self.EndPl_HzEdgeDistNS._LockableEntry__Lock.Get():
            if dim(self.EndPl_BoltDiameter._LockableCombobox__Combobox.Get()) > 1.0:
                self.EndPl_HzEdgeDistNS._LockableEntry__Entry.Set( 1.5)
            else:
                self.EndPl_HzEdgeDistNS._LockableEntry__Entry.Set( 1.25)

    def set_EndPl_HzEdgeDistFS(self,evt):
        if not self.EndPl_HzEdgeDistFS._LockableEntry__Lock.Get():
            if dim(self.EndPl_BoltDiameter._LockableCombobox__Combobox.Get()) > 1.0:
                self.EndPl_HzEdgeDistFS._LockableEntry__Entry.Set( 1.5)
            else:
                self.EndPl_HzEdgeDistFS._LockableEntry__Entry.Set( 1.25) 

    def set_EndPl_Vt2FrstHole(self, evt):
        if not self.EndPl_Vt2FrstHole._LockableEntry__Lock.Get():
            self.EndPl_Vt2FrstHole._LockableEntry__Entry.Set(  2.5)

    def set_EndPl_VtHoleSpacing(self, evt):
        if not self.EndPl_VtHoleSpacing._LockableEntry__Lock.Get():
            self.EndPl_VtHoleSpacing._LockableEntry__Entry.Set( 3.0)

    def set_EndPl_VtEdgeDistance(self, evt):
        if not self.EndPl_VtEdgeDistance._LockableEntry__Lock.Get():
            if dim(self.EndPl_BoltDiameter._LockableCombobox__Combobox.Get()) > 1.0:
                self.EndPl_VtEdgeDistance._LockableEntry__Entry.Set( 1.5)
            else:
                self.EndPl_VtEdgeDistance._LockableEntry__Entry.Set( 1.25)

    def set_EndPl_BottomEdgeDistance(self, evt):
        if not self.EndPl_BottomEdgeDistance._LockableEntry__Lock.Get():
            if dim(self.EndPl_BoltDiameter._LockableCombobox__Combobox.Get()) > 1.0:
                self.EndPl_BottomEdgeDistance._LockableEntry__Entry.Set( 1.5)
            else:
                self.EndPl_BottomEdgeDistance._LockableEntry__Entry.Set( 1.25)

    def set_EndPl_HzHoleSpacing(self, evt):
        if not self.EndPl_HzHoleSpacing._LockableEntry__Lock.Get():
            self.EndPl_HzHoleSpacing._LockableEntry__Entry.Set( 3.0)


    def _pack_ConnectionMaterial(self, atts):
        return lambda evt: self.pack_ConnectionMaterial(evt, atts)

    def pack_ConnectionMaterial(self,evt, atts):
        for k in atts:
            for att in atts[k]:
                getattr(self,att).PackForget()
        if getattr(self,'Connection').Get() in ['End Plate','Erection Plate','Plain end']:
            for att in atts[getattr(self,'Connection').Get()]:
                getattr(self,att).Pack(side=TOP, expand = NO, anchor = NW)
        if getattr(self,'Connection').Get() in ['Shear','End Plate Plus Shear']:
            att_curr = atts[getattr(self,'Connection').Get()]
            if 'Slot' not in getattr(self,'Shear_HoleType')._LockableCombobox__Combobox.Get():
                rem = ['Shear_SlotOnMember','Shear_WasherPlateLenght','Shear_WasherPlateWidth','Shear_WasherPlateThickness','Shear_SlotLength','Shear_SlotRotation']
                att_curr = [a for a in att_curr if a not in rem]
            else:
                if getattr(self,'Shear_SlotOnMember').Get():
                    rem = ['Shear_WasherPlateLenght','Shear_WasherPlateWidth','Shear_WasherPlateThickness']
                    att_curr = [a for a in att_curr if a not in rem]
            for att in att_curr:
                getattr(self,att).Pack(side=TOP, expand = NO, anchor = NW)

    def _set_ClosurePlateType(self):
        return lambda evt: self.set_ClosurePlateType(evt)

    def set_ClosurePlateType(self,evt):
        if getattr(self,'Connection').Get() in ['End Plate']:
            getattr(self,'ClosurePlateType').Set('None')

    def _pack_ClosurePlate(self):
        return lambda evt: self.pack_ClosurePlate(evt)

    def pack_ClosurePlate(self,evt):
        atts = ['ClosurePlateType','ClosurePlThickness','ClosurePlHeight','ClosurePlLength','ClosurePlClip','ClosurePlXOffset','ClosurePlGrade','ClosurePlSurfaceFinish','ClosurePlAddWeld','ClosurePlWeldSize']
        for att in atts:
            getattr(self,att).PackForget()

        getattr(self,'ClosurePlateType').Pack(side=TOP, expand = NO, anchor = NW)
        if getattr(self,'ClosurePlateType').Get() in ['Capped']:
            getattr(self,'ClosurePlateType').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlThickness').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlHeight').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlLength').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlClip').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlGrade').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlSurfaceFinish').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlAddWeld').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlWeldSize').Pack(side=TOP, expand = NO, anchor = NW)
        elif getattr(self,'ClosurePlateType').Get() in ['Nested']:
            getattr(self,'ClosurePlateType').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlThickness').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlHeight').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlLength').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlClip').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlXOffset').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlGrade').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlSurfaceFinish').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlAddWeld').Pack(side=TOP, expand = NO, anchor = NW)
            getattr(self,'ClosurePlWeldSize').Pack(side=TOP, expand = NO, anchor = NW)


    def _pack_connOperation(self, atts):
        return lambda evt: self.Pack_ConnOperation(evt, atts)

    def Pack_ConnOperation(self,evt, atts):
        for a in atts:
            getattr(self,a).PackForget()#['Angle','Pipe','W flange','W Tee','Channel','HSSTS']
        ops = []
        for face in ['Top','Bottom']:
                getattr(self,face+'OperationType_'+'End').Pack(side=TOP, expand = NO, anchor = NW)
                if getattr(self,face+'OperationType_'+'End')._LockableCombobox__Combobox.Get() in ['Cope plain']:
                    ops = [
                        face+'Length_',
                        face+'Cope_',
                        face+'CopeRadius_',
                    ]
                    for op in ops:
                        getattr(self,op).Pack(side=TOP, expand = NO, anchor = NW)
                elif getattr(self,face+'OperationType_'+'End')._LockableCombobox__Combobox.Get() in ['Cope field weld']:
                    ops = [
                        face+'Length_',
                        face+'Cope_',
                        face+'ReentRadius_',
                        face+'GrooveAngle_',
                    ]
                    for op in ops:
                        getattr(self,op).Pack(side=TOP, expand = NO, anchor = NW)
                elif getattr(self,face+'OperationType_'+'End')._LockableCombobox__Combobox.Get() in ['Cope shop weld']:
                    ops = [
                        face+'Length_',
                        face+'Cope_',
                        face+'Web_',
                        face+'ReentRadius_',
                        face+'GrooveAngle_',
                    ]
                    for op in ops:
                        getattr(self,op).Pack(side=TOP, expand = NO, anchor = NW)
                elif getattr(self,face+'OperationType_'+'End')._LockableCombobox__Combobox.Get() in ['Cut flange width']:
                    ops = [
                        face+'LengthNS_',
                        face+'LengthFS_',
                        face+'FlangeWidth_',
                    ]
                    for op in ops:
                        getattr(self,op).Pack(side=TOP, expand = NO, anchor = NW)
                elif getattr(self,face+'OperationType_'+'End')._LockableCombobox__Combobox.Get() in ['Cut flange flush']:
                    ops = [
                        face+'LengthNS_',
                        face+'LengthFS_',
                    ]
                    for op in ops:
                        getattr(self,op).Pack(side=TOP, expand = NO, anchor = NW)
                elif getattr(self,face+'OperationType_'+'End')._LockableCombobox__Combobox.Get() in ['Notch','Notch NS/FS',
                                                                         'Notch near side','Notch far side',
                                                                         'Notch top','Notch bottom']:
                    ops = [
                        face+'Length_',
                        face+'Width_',
                        face+'NotchOffset_',
                        face+'NotchRadius_',
                    ]
                    for op in ops:
                        getattr(self,op).Pack(side=TOP, expand = NO, anchor = NW)
        #add gage 


def CreateCustomMultiEditableUI(self, model, gadget_factory):
    (primaries,
     primaries_controller,
     main_column,
     common_column_fold_id,
     is_end_conn,
     ) = _CreateCustomMultiEditableUI_common(self, model, gadget_factory)
    
    self_class = self.__class__
    screen_controller = ScreenController()
    screen_controller.End = self.End
    screen_controller.MultiEdit = False
    if len(model) > 1:
        screen_controller.MultiEdit = True
    
    gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.end_leaf(self_class, f),
        'Information',
        '',
        common_column_fold_id +self.End+ 'conn_settings',
        common_column_fold_id +self.End+ 'conn_settings_leaf',)

    if is_end_conn:
        is_component_edit = gp.InStandAloneEdit.Is(self)
        is_member_edit = not is_component_edit
        if is_member_edit:
            model_controller = gp.SyncSubdialogController(model)
            gadget_factory.LoadSaveLeaf(
                main_column,
                model_controller,
                lambda f: screen_controller.member_end_info_frame(f),
                'Member','',
                common_column_fold_id +self.End+ '_member_end',
                common_column_fold_id +self.End+ '_member_end_leaf',)    

    gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.conn_type_leaf(self_class, f),
        'Connection Specifications',
        '',
        common_column_fold_id + self.End + 'conn_type',
        common_column_fold_id + self.End + 'conn_type_leaf',
        )

    if is_end_conn:
        is_component_edit = gp.InStandAloneEdit.Is(self)
        is_member_edit = not is_component_edit
        if is_member_edit:
            model_controller = gp.SyncSubdialogController(model)
            gadget_factory.LoadSaveLeaf(
                main_column,
                model_controller,
                lambda f: screen_controller.setback(self_class,f),
                'Setback Settings','',
                common_column_fold_id +self.End+ 'setbacks2',
                common_column_fold_id +self.End+ 'setbacks2_leaf',)


    gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.op_settings_leaf(self_class, f),
        'Material Operations',
        '',
        common_column_fold_id +self.End+ 'op_settings',
        common_column_fold_id +self.End+ 'op_settings_leaf',
        )

    gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.end_prep_leaf(self_class, f),
        'End Preperations',
        '',
        common_column_fold_id + self.End + 'end_prep',
        common_column_fold_id + self.End + 'end_prep_leaf',)
    
    gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.ClosurePlate(self_class, f),
        'Cap Plate',
        '',
        common_column_fold_id +self.End+ 'cap_plate',
        common_column_fold_id +self.End+ 'cap_plate',) 

    gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.EndConn_erection_pl_leaf(self_class, f),
        'Erection plate connection',
        '',
        common_column_fold_id + self.End + 'erc_pl_conn',
        common_column_fold_id + self.End + 'erc_pl_conn_leaf',
        )

    EndPlMaterial = gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.EndPlMaterial(self_class, f),
        'EndPl Material',
        '',
        common_column_fold_id +self.End+ 'end_pl_mtrl',
        common_column_fold_id +self.End+ 'end_pl_mtrl',) 
    ShearMaterial = gadget_factory.LoadSaveLeaf(
        main_column,
        primaries_controller,
        lambda f: screen_controller.ShearMaterial(self_class, f),
        'Shear Material',
        '',
        common_column_fold_id +self.End+ 'shear_mtrl',
        common_column_fold_id +self.End+ 'shear_mtrl',) 

    image_cavity = Subdialog(EndPlMaterial.imageCavity)
    image_cavity.image(
        os.path.join(
            os.path.dirname(__file__),
            'Images',
            '',
            'EndPlateDiagram.png'
        )
    )
    primaries_controller.control_subdialog(image_cavity)

    image_cavity = Subdialog(ShearMaterial.imageCavity)
    image_cavity.image(
        os.path.join(
            os.path.dirname(__file__),
            'Images',
            '',
            'ShearMaterialDiagram.png'
        )
    )
    primaries_controller.control_subdialog(image_cavity)


