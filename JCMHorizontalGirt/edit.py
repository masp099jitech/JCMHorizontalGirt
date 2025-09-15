import edit_abm
import MemberBase
import dialog.button as btn
import dialog.checkbox as check
import dialog.choose_file as choose
import dialog.combobox as combo
import dialog.dimension as dim
import dialog.entry as ent
import dialog.hidden
import dialog.radio as radio
from dialog.lockablefield import LockableEntry, LockableCombobox, LockableCheckbox
from dialog.choose_file import ForceChooseFinish
from dialog.rules import Disable, Changed, Always
from tkinter import TOP,BOTTOM,RIGHT,LEFT,NO,YES, W,NW,E, W
import sds2.utility.gadget_protocol as gp
import sds2.utility.gadget_protocol_member as gpm
from dialog.dimension import DimensionStyled
from bolt_utilities.bolt_utilities import avail_bolts_with_units
import model
import math
from job import Job
import tkinter as tk
from shape import Shape
from guiutility.section_size_grade_controller import SectionSizeGradePropertyController
from JiTechAPI import Lists as menu

job_grade_choices_for_mtrl_type = lambda mtrl_type: list(Job().steel_grades('WFlange' if mtrl_type == 'W flange' else mtrl_type).keys())


allowed_mtrl_types = (
    'Angle',
)

def generalColumnGroups(parent):
    cg = parent.column_group_begin()
    LFT = cg.column()
    MID = cg.column()
    RHT = cg.column()

    LABEL_WIDTH = 20
    LFT.label_width = LABEL_WIDTH
    MID.label_width = LABEL_WIDTH
    RHT.label_width = LABEL_WIDTH

    GENERAL_ATT_COLUMN_STYLE = { "padx": 6 }
    LFT.Pack(**GENERAL_ATT_COLUMN_STYLE)
    MID.Pack(**GENERAL_ATT_COLUMN_STYLE)
    RHT.Pack(**GENERAL_ATT_COLUMN_STYLE)

    return LFT, MID, RHT

def generalColumnGroups(parent):
    cg = parent.column_group_begin()
    LFT = cg.column()
    MID = cg.column()
    RHT = cg.column()

    GENERAL_ATT_COLUMN_STYLE = { "padx": 6 }
    LFT.Pack(**GENERAL_ATT_COLUMN_STYLE)
    MID.Pack(**GENERAL_ATT_COLUMN_STYLE)
    RHT.Pack(**GENERAL_ATT_COLUMN_STYLE)

    return LFT, MID, RHT

#GENERAL BANNER BUTTONS CONTROLLERS
class RotationController(dialog.controller.ItemController):
    """
    gets and sets rotation for the column.
    displays the rotation in degrees.
    stores the rotation in radians.
    """

    def __init__(self, getter, setter, name):
        dialog.controller.ItemController.__init__(self, name)
        self.name = name
        self.Getter = getter
        self.Setter = setter

    def __new__(cls, getter, setter=None, name=None):
        if name is None:
            name = getter
        return super(RotationController, cls).__new__(cls, name)

    def Get(self, model):
        try:
            return math.degrees(getattr(model, self.Getter)())
        except:
            return math.degrees(model.rotation)

    def Set(self, model, value):
        getattr(model, self.Setter)(math.radians(value))

class Rotation0_90(dialog.entry.Entry):
    def __init__(
            self, parent, name, label=None, default=None, entry_type='normal'):
        if entry_type == 'setup':
            dialog.entry.Entry.__init__(
                self, parent, 'rotation', float, label, default=default)
        else:
            dialog.entry.Entry.__init__(
                self,
                parent,
                RotationController(
                    'GetRotation', 'SetRotation', 'rotation'),
                float,
                label,
                default=default)

        # make these ttk buttons???
        zeroBtn = btn.Button(self, '0', lambda *args: self.Set(0.))
        zeroBtn.widget.configure(height=1, padx=4, pady=0, width=1)
        self.widget.tk.eval(
            'setup_widget_accel %s {%s}' % (str(zeroBtn.widget), '_0'))
        zeroBtn.Pack(side=tk.LEFT)
        zeroBtn.widget.bind(
            '<ButtonPress>', lambda ev: zeroBtn.widget.focus_set())
        self.zeroBtn = zeroBtn

        ninetyBtn = btn.Button(
            self, '90', lambda *args: self.Set(90.))
        ninetyBtn.widget.configure(height=1, padx=4, pady=0, width=1)
        self.widget.tk.eval(
            'setup_widget_accel %s {%s}' % (str(ninetyBtn.widget), '_90'))
        ninetyBtn.Pack(side=tk.LEFT)
        ninetyBtn.widget.bind(
            '<ButtonPress>', lambda ev: ninetyBtn.widget.focus_set())
        self.ninetyBtn = ninetyBtn
class ScreenController:
    def setup_general_settings(self, cls, Class, f):
        cg = f.column_group_begin()
        c1, c2, c3 = generalColumnGroups(cg)
        col3_label_width = 22
        c1.label_width = col3_label_width
        c2.label_width = col3_label_width
        c3.label_width = col3_label_width


        setattr(self,'choose_ss', choose.ChooseMtrl(c1,'section_size',allowed_mtrl_types,label='Section size:',use_ttk=True,) )
        setattr(self,'pcmk_entry', ent.Entry(c1,'member_piecemark',str,label='Piecemark:'))
        setattr(self,'grade', combo.Combobox(c1,'grade',job_grade_choices_for_mtrl_type('Channel'),"Grade:"))
        setattr(self,'sequence', gpm.ChooseSequence(c1,gpm.MemberAttrController('ErectionSequence'),'Sequence:'))
        #setattr(self,'edgeOfSlab', ent.Entry(c1,'EdgeOfSlab',DimensionStyled(),'Edge of Slab:'))
        #setattr(self,'beamGage', ent.Entry(c1,'BeamGage',DimensionStyled(),'Beam Gage:'))
        
        ForceChooseFinish(c1,'force_default_finish','default_finish_id','Surface finish:',refidx=cls.default_finish_id) 
        setattr(self,'galvanized',check.Checkbox(c1, 'galvanized', 'Galvanized'))
        setattr(self,'graphical',check.Checkbox(c1, 'graphical', 'Graphical'))
        #ent.Entry(c1,'Test',str,'Test:')
        setattr(self,'process',check.Checkbox(c3, 'process', 'Process'))
        setattr(self,'needs_detail',check.Checkbox(c3, 'needs_detail', 'Needs detail'))

        #setattr(self,'Type',combo.Combobox(c2,'Type',['L','Angle','Z','C'],'Pour Stop Type:'))
        #L/Z/C
        #setattr(self,'Thickness', ent.Entry(c2,'Thickness',DimensionStyled(),'Thickness:'))
        #setattr(self,'HorizLegWidth', LockableEntry(c2,'lock_HorizLegWidth','HorizLegWidth',DimensionStyled(),'Horiz leg width:'))
        #setattr(self,'VertLegWidth', ent.Entry(c2,'VertLegWidth',DimensionStyled(),'Vert leg width:'))
        #setattr(self,'horizWidthCZ', ent.Entry(c2,'horizWidthCZ',DimensionStyled(),'\'C\'-\'Z\' horiz width:'))
        #setattr(self,'InsideBendRadius', LockableEntry(c2,'lock_InsideBendRadius','InsideBendRadius',DimensionStyled(),'Inside Bend Radius:'))#._LockableEntry__Lock
        setattr(self,'rotate90', Rotation0_90(c2, 'rotation', 'Member Rotation:', entry_type="not setup"))
        self.rotate90.width = 10
        setattr(self,'SideToStick', combo.Combobox(c2 , 'SideToStick', ['Long','Short'], 'Side To Stick:'))
        setattr(self,'toe_dir', combo.Combobox(c2 , 'toe_dir', ['In','Out'], 'Toe:'))
        setattr(self,'centered', combo.Combobox(c2 , 'centered', ['Yes','No'], 'Centered:'))
        #AngleSectionSize = choose.ChooseMtrl(c2, 'AngleSectionSize', ['Angle'], 'Section Size:')
        getattr(self,'SideToStick').EnableIf('(\'L\' in section_size and centered in \'Yes\') or (\'HSS\' in section_size and centered in \'No\')',[getattr(self,'centered'),getattr(self,'choose_ss')])
        getattr(self,'SideToStick').DisableIf('(\'L\' not in section_size and \'HSS\' not in section_size) or (\'L\' in section_size and centered in \'No\') or (\'HSS\' in section_size and centered in \'Yes\')',[getattr(self,'centered'),getattr(self,'choose_ss')])
        getattr(self,'toe_dir').EnableIf('\'L\' in section_size ',[getattr(self,'choose_ss')])
        getattr(self,'toe_dir').DisableIf('not \'L\' in section_size ',[getattr(self,'choose_ss')])
        
        import edit_model_comp
        val = edit_model_comp.modelcomplete_entries( c3 )
        print(str(val.list_widgets()))#GetWidget("model_complete_date"))
        entries = val.find_type(dialog.entry.Entry)
        combos = val.find_type(dialog.combobox.Combobox)
        checks = val.find_type(dialog.checkbox.Checkbox)
        self.modcomp = entries[0]
        #restrictive_model_comp_gui
        #a_restrictive_model_comp
        self.comboboxentry = combos[0]
        self.checkboxentry = checks[0]
        print(self.comboboxentry.name)
        print(self.checkboxentry.name)
        bare = self.modcomp._Entry__Entry   # the inner BareEntry
        getattr(self,'graphical').DisableIf('graphical == graphical',[getattr(self,'graphical')])
        edit_abm.abm_entries(c3.frame())

        def update_graphical(evt):
            if getattr(self,'modcomp').Get() in ['**NOT SET**']:
                getattr(self,'graphical').Set(False)
                self.checkboxentry.Set(False)
                self.comboboxentry.Set('Legacy')
            if getattr(self,'modcomp').Get() not in ['**NOT SET**']:
                getattr(self,'graphical').Set(True)
                self.checkboxentry.Set(True)
                self.comboboxentry.Set('Restrictive')

        self.modcomp.AddRule(Changed, update_graphical)
        self.comboboxentry.EnableIf('model_complete_date not in [\'**NOT SET**\']',[self.modcomp])
        self.checkboxentry.EnableIf('model_complete_date not in [\'**NOT SET**\']',[self.modcomp])
        self.modcomp.EnableIf('\'A\' == \'A\'',[self.modcomp])



        def update_grade_by_section_size(evt):
            if self.choose_ss.Get():
                current_grade = self.grade.Get()
                self.grade.Delete(0, len(self.grade.combo.AllValues) - 1)
                job_grades = job_grade_choices_for_mtrl_type(
                    Shape(self.choose_ss.Get()).type()
                )
                for index, grade_str in enumerate(job_grades):
                    self.grade.Insert(grade_str, index)

                self.grade.Set(
                    current_grade
                    if current_grade in self.grade.combo.AllValues
                    else self.grade.combo.AllValues[0]
                )


        #for some reason ShapesForChooseMtrl effs up label_width, so do after all entries
        choosemtrl_shapes = Class.ShapesForChooseMtrl()
        if choosemtrl_shapes:
            self.choose_ss.MtrlList = set(s.type() for s in choosemtrl_shapes)
            self.choose_ss.Shapes = choosemtrl_shapes
        cg.column()  # how to put space in between columns???

        dialog.hidden.Hidden(f, 'member_number', int, '')
        def auto_update_in_abm(args):
            root = self.choose_ss.root
            if root:
                args_model = args['model']
                mn = args_model['member_number']
                # get a copy of the member
                #mem_copy = MemberBase.GetMember(mn, False)  # bombs due to invalid free
                mem_copy = cls.__class__()
                # update the section_size
                mem_copy.AngleSectionSize = args_model['AngleSectionSize']
                mem_copy.grade = args_model['grade']
                # don't need any other attrs because none impact if qualified
                is_qualified = mem_copy.is_abm_qualified  # ask the copy if it is qualified
                root.display.Set('in_abm', args_model.number, is_qualified)

        self.sequence.entry.widget.configure( width = 22 )
        self.choose_ss.AddRule(Always, update_grade_by_section_size)
        #self.choose_ss.AddRule(Changed, auto_update_in_abm)

        return f




def CreateCustomMultiEditableUI(self, model, gadget_factory):
    self_class = self.__class__
    cntrl = ScreenController()
    self_module_class = '%s_%s' % (self_class.__module__, self_class.__name__)
    model_complete_controller = gp.ModelCompleteSubdialogController('model_complete_date',
                                                                    model,
                                                                    autosynchronize=True,
                                                                    auto_restrictive_name='a_restrictive_model_comp',
                                                                    restrictive_name='restrictive_model_comp_gui',)

    banner_fold_id = self_module_class + 'GenSettingsSetup'
    gadget_factory.LoadSaveBanner(model_complete_controller,lambda f: cntrl.setup_general_settings(self, self_class, f),
                                    'General settings','', banner_fold_id,self_module_class + 'GenSettingsSetup_form',
                                    ignore=['graphical',
                                            'model_complete_date',
                                            'a_restrictive_model_comp',
                                            'restrictive_model_comp_gui',
                                            'member_piecemark',
                                            'member_number',] + edit_abm.abm_ignored,)
    banner_fold_id = self_module_class + 'StudSettingsSetup1'
    for subdialog in model_complete_controller.subdialogs:
        subdialog.controller = SectionSizeGradePropertyController()
