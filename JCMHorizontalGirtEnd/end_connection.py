from FloatComparison import feq
from dimension_routines import dtodim
import sds2.obj as obj
import model



model_error = obj.model.error
'''
THIS FILE IS EXCLUSIVELY RESPONSIBLE FOR COMMUNICATION BETWEEN THE MEMBER AND THE 'END COMPONENTS'
'''

class EndConnection(object):

    '''
    Properties that edit main member
    '''
    @property
    def Endid(self):
        return 0 if self.End in ['Left'] else 1

    @property
    def _shared_connection_setting(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_shared_connection_setting')

    @_shared_connection_setting.setter
    def _shared_connection_setting(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_shared_connection_setting', val)

    #PRIMARY/SECONDARY

    @property
    def _lock_is_primary(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_lock_is_primary')

    @_lock_is_primary.setter
    def _lock_is_primary(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_lock_is_primary', val)

    @property
    def _is_primary(self):
        conn_setting = {'Primary':True,'Secondary':False}
        mb = obj.mb_from_mn(self.member_number)
        if self._lock_is_primary:
            val = conn_setting[self._shared_connection_setting]
        else:
            val = getattr(mb,self.End+'_is_primary')
        return val

    @property
    def _setback_type(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb, self.End+'_setback_type')

    @_setback_type.setter
    def _setback_type(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb, self.End+'_setback_type',val)

    @property
    def _clearance_type(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb, self.End+'_clearance_type')

    @_clearance_type.setter
    def _clearance_type(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb, self.End+'_clearance_type',val)

    @property
    def _setback_input(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb, self.End+'_setback_input')

    @_setback_input.setter
    def _setback_input(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb, self.End+'_setback_input',val)

    @property
    def _clearance_input(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb, self.End+'_clearance_input')

    @_clearance_input.setter
    def _clearance_input(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb, self.End+'_clearance_input',val)

    @property
    def ClosurePlThickness(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_ClosurePlThickness')

    @ClosurePlThickness.setter
    def ClosurePlThickness(self,val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_ClosurePlThickness',val)

    @property
    def ClosurePlateType(self):
        mb = obj.mb_from_mn(self.member_number)
        return mb.Left_ClosurePlateType if self.End in ['Left'] else mb.Right_ClosurePlateType

    @ClosurePlateType.setter
    def ClosurePlateType(self,val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_ClosurePlateType',val)

    @property
    def EndPl_PlateThickness(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_EndPl_PlateThickness')

    @EndPl_PlateThickness.setter
    def EndPl_PlateThickness(self,val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_EndPl_PlateThickness',val)

    @property
    def Connection(self):
        mb = obj.mb_from_mn(self.member_number)
        return mb.Left_Connection if self.End in ['Left'] else mb.Right_Connection

    @Connection.setter
    def Connection(self,val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_Connection',val)

    @_is_primary.setter
    def _is_primary(self, val):
        conn_setting = {'Primary':True,'Secondary':False}
        if self._lock_is_primary:
            val = conn_setting[self._shared_connection_setting]
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_is_primary', val)

    @property
    def _lock_setback(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_lock_setback')

    @_lock_setback.setter
    def _lock_setback(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_lock_setback', val)


    @property
    def main_material_setback(self):
        try:
            mb = obj.mb_from_mn(self.member_number)
            return getattr(mb,self.End.lower()+'_setback')
        except model_error:
            pass

    @main_material_setback.setter
    def main_material_setback(self, sb):
        try:
            mb = obj.mb_from_mn(self.member_number, True)
            setattr(mb,self.End.lower()+'_setback', sb)
        except model_error:
            pass
    
    @property
    def _EndCutAngle(self):
        mb = obj.mb_from_mn(self.member_number, True)
        return getattr(mb,''+self.End+'EndCutAngle')

    @_EndCutAngle.setter
    def _EndCutAngle(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,''+self.End+'EndCutAngle',val)

    @property
    def WebCut_End(self):
        mb = obj.mb_from_mn(self.member_number, True)
        return getattr(mb,'WebCut'+self.End+'End')

    @WebCut_End.setter
    def WebCut_End(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,'WebCut'+self.End+'End',val)

    @property
    def FlangeCut_End(self):
        mb = obj.mb_from_mn(self.member_number, True)
        return getattr(mb,'FlangeCut'+self.End+'End')

    @FlangeCut_End.setter
    def FlangeCut_End(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,'FlangeCut'+self.End+'End',val)

    @property
    def CutType_(self):
        mb = obj.mb_from_mn(self.member_number, True)
        return getattr(mb,'CutType' + self.End)

    @CutType_.setter
    def CutType_(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,'CutType' + self.End,val)

    @property
    def WebCutAngle_(self):
        mb = obj.mb_from_mn(self.member_number, True)
        return getattr(mb, 'WebCutAngle' + self.End)

    @WebCutAngle_.setter
    def WebCutAngle_(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb, 'WebCutAngle' + self.End, val)

    @property
    def FlangeCutAngle_(self):
        mb = obj.mb_from_mn(self.member_number, True)
        return getattr(mb, 'FlangeCutAngle' + self.End)

    @FlangeCutAngle_.setter
    def FlangeCutAngle_(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb, 'FlangeCutAngle' + self.End, val)

    @property
    def _setback_type(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_setback_type')

    @_setback_type.setter
    def _setback_type(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_setback_type', val)

    @property
    def _lock_minusDim(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_lock_minusDim')

    @_lock_minusDim.setter
    def _lock_minusDim(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_lock_minusDim', val)
    
    @property
    def _minusDim(self):
        mb = obj.mb_from_mn(self.member_number)
        return getattr(mb,self.End+'_minusDim')

    @_minusDim.setter
    def _minusDim(self, val):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End+'_minusDim', val)

    @property
    def elevation(self):
        try:
            return obj.mo_e(self.member_number, 0 if self.End in ['Left'] else 1).location.z
        except model_error:
            return 0.

    @elevation.setter
    def elevation(self, z):
        mb = obj.mb_from_mn(self.member_number, True)
        setattr(mb,self.End.lower()+'_elevation', z)
        return z

    def Description(self):
        return self.End+' End JCM'


    def IsAllowedOnMember(self, member_number):
        if model.member(member_number).custom_class_name not in ['JCMHorizontalGirt']:
            return False
        return True

    def OnMemberCopy(self):
        self.mn = self.member_number
        pass 

    def CanBeCopiedToOtherMembers(self):
        return True

    def OnErase(self):
        self.graphical = True
        self.ResetMaterialCreationPhases()
        self.turn_solids_off()

    @staticmethod
    def IsEraseable():
        return False

    @staticmethod
    def IncludedInAddTool():
        return False


