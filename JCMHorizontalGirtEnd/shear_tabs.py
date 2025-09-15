from Component import GetLiveComponentsOnMember
import sds2.obj as obj
from Designable.Proxies import MtrlCut
from Designable.Proxies import Weld
from Designable.Proxies import RectPlate
from Designable.Proxies import Hole as HoleDP
from Designable.Proxies import Bolt as BoltDP
import model
from shape import Shape
from Point3D import Point3D
from Transform3D import Transform3D
import Transform3D as x3d
from JiTechAPI.Lists import customcolors
import JiTechAPI.BasisTesting as BT
import Designable.Existing as DE
from member import Member
import Layout3D 
import JiTechAPI.BasisTesting as BT
from param import dim
import math
from point import Point
import Designable.Proxies as Proxies
weld_add = Proxies

end_str = {0:'left',
           1:'right'
           }

end_str_up = {0:'Left',
              1:'Right'
              }
def getMin(self):
	mb = obj.mb_from_mn(self.member_number)
	minus = self.auto_minusdim()
	stbk = mb.auto_material_setback(end_str_up[self.Endid])
	if self.Connection in ['End Plate Plus Shear']:
		minus = minus + self.EndPl_PlateThickness
	return mb, minus, stbk

def AddConnection(self, add_mat=None):
	auto_Shear_TopOfPlate(self)
	self.Shear_VtHoleSpacing = float(self.Shear_VtHoleSpacing_flt)
	self.Shear_HzHoleSpacing = float(self.Shear_HzHoleSpacing_flt)
	ns = ShearTabMaterial(self, side = 'NS')
	fs = ShearTabMaterial(self, side = 'FS')
	ns_w = None
	fs_w = None
	if 'Slot' in self.Shear_HoleType and not self.Shear_SlotOnMember:
		ns_w = AddWasherPlates(self,"NS")
		fs_w = AddWasherPlates(self,"FS")
	AddBoltsShear(self, ns, fs, ns_w, fs_w)

	#if add_mat not in [None]:
	addLayoutWeld(self,ns,"NS",add_mat)
	addLayoutWeld(self,fs,"FS",add_mat)

	

def weld_Add(self,mtrl,prefix,aux_mtrl):
    wl = weld_add.Weld()
    wl.Length = self.auto_EndPl_PlateThickness()+0.5
    wl.Material = [mtrl]
    #wl.WeldTo = [aux_mtrl]
    wl.Type = getattr(self,"Shear_"+prefix+"PrimaryWeldType")
    wl.Size = getattr(self,"Shear_"+prefix+"PrimaryWeldSize")
    #wl.LeftSetback = getattr(self,prefix+"_LeftSetback")
    #wl.RightSetback = getattr(self,prefix+"_RightSetback")
    wl.FieldWeld = 'No'#getattr(self,prefix+"_FieldWeld")
    #wl.GrooveAngle = getattr(self,prefix+"_GrooveAngle")
    #if "Yes" in getattr(self,prefix+"_FilletBackUpWeld") and getattr(self,prefix+"_WeldType") in ['Square groove']:
    #    wl.arrow_fillet_back = "Yes" 
    wl.create()	

def ShearTabMaterial(self, side = 'NS'):
	LocateAllowedMembers(self, side)
	mb ,minus , stbk = getMin(self)
	if getattr(self,'Shear_'+side+'AttachToSuppMem') and getattr(self,'Connection') not in ['End Plate Plus Shear']:
		minus = getattr(self,'SuppMem_Thickness')
	self.pt = Point3D(model.member(self.member_number).ends[self.Endid].location)
	self.T = Transform3D(BT.Mem_X(self,self.member_number) ,BT.Mem_Y(self,self.member_number),BT.Mem_Z(self,self.member_number),self.pt)
	self.Shear_PlateWidth = (stbk - minus) + self.Shear_MemEdgeDist + (self.Shear_HzHoleSpacing * (self.Shear_Columns - 1) + self.Shear_HzEdgeDistance)
	rp = RectPlate()
	rp.Member = getattr(self,'Shear_'+side+'SuppMem') if getattr(self,'Shear_'+side+'SuppMem') != 0 and getattr(self,'Shear_'+side+'AttachToSuppMem') else self.member_number
	rp.Point1 = self.pt 
	rp.Point2 = self.pt + (self.T.GetBasisVectorX() * (self.Shear_PlateWidth))
	rp.MaterialGrade = 'A572-50'
	rp.Width = self.Shear_PlateLength#self.auto_EndPl_PlateWidth()
	rp.Thickness = self.Shear_PlateThickness#self.auto_EndPl_PlateThickness()
	rp.MaterialOriginPoint =  "Center"
	rp.MaterialType =  "Plate"
	rp.WorkpointSlopeDistance = rp.Point1.Distance(rp.Point2)
	rp.MaterialColor3d = customcolors['component']
	TransMat, RotMat = TransformBasedOnWebOrFlange(self, side)
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	rp.SetTransform(T)
	rp.Add()
	return rp

def AddWasherPlates(self, side = 'NS'):
	rp = RectPlate()
	rp.Member = getattr(self,'Shear_'+side+'SuppMem') if getattr(self,'Shear_'+side+'SuppMem') != 0 and getattr(self,'Shear_'+side+'AttachToSuppMem') else self.member_number
	rp.Point1 = self.pt 
	rp.Point2 = self.pt + (self.T.GetBasisVectorX() * (self.auto_Shear_WasherPlateLenght()))
	rp.MaterialGrade = 'A572-50'
	rp.Width = self.auto_Shear_WasherPlateWidth()
	rp.Thickness = self.auto_Shear_WasherPlateThickness()
	rp.MaterialOriginPoint =  "Center"
	rp.MaterialType =  "Plate"
	rp.WorkpointSlopeDistance = rp.Point1.Distance(rp.Point2)
	rp.MaterialColor3d = (240, 123, 108)
	TransMat, RotMat = TransformBasedOnWebOrFlange(self, side,washer = True)
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	rp.SetTransform(T)
	rp.Add()
	return rp



def TransformBasedOnWebOrFlange(self, side = 'NS', washer = False):
	mb ,minus , stbk = getMin(self)
	s = Shape(mb.section_size)
	if getattr(self,'Shear_'+side+'AttachToSuppMem') and getattr(self,'Connection') not in ['End Plate Plus Shear']:
		minus = getattr(self,'SuppMem_Thickness')

	if self.End in ['Right']:
		j = -1
		y_rot = 0.0
	else:
		j = 1
		y_rot = 180.0


	TransMat = [0.0,0.0,0.0]
	RotMat = [0.0,0.0,0.0]
	washer_shift = 0.0 if not washer else (self.auto_Shear_WasherPlateThickness() + self.Shear_PlateThickness)/2.0
	washer_vt_shift = 0.0 if not washer else (self.Shear_HzEdgeDistance -( self.auto_Shear_slotLength()/2.0 ) - (1.5 - self.auto_shearRadius()))
	washer_hz_shift = 0.0 if not washer else (self.Shear_Vt2FrstHole - (1.5)) - self.Shear_TopOfPlate
	if s.mtrl_type in ['Tube']:
		if mb.centered in ['No']:
			if mb.SideToStick in ['Short']:
				if self.Shear_ConnectTo in ['Flange']:
					if side in ['NS']:
						trans_z = -((self.Shear_PlateThickness/2.0) + (self.Shear_Tolerance/2.0) + washer_shift)
					else:
						trans_z = s.depth + (self.Shear_PlateThickness/2.0) + (self.Shear_Tolerance/2.0) + washer_shift
					TransMat = [
					j*( (self.Shear_PlateWidth) + minus - washer_vt_shift),#j*( (self.Shear_PlateWidth)),#self.auto_minusdim()
					-self.Shear_TopOfPlate -washer_hz_shift,#self.EndPl_PlateWidthNS,
					trans_z,#self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
					]
					RotMat = [math.radians(0.0),math.radians(y_rot),math.radians(0.0)]
				else:
					if side in ['NS']:
						trans_y = -((s.bf + self.Shear_PlateThickness)/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
					else:
						trans_y = ((s.bf + self.Shear_PlateThickness)/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
					TransMat = [
					j*((self.Shear_PlateWidth) + minus - washer_vt_shift),#j*((self.Shear_PlateWidth)),
					trans_y,#self.EndPl_PlateWidthNS,
					self.Shear_TopOfPlate +washer_hz_shift,#self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
					]
					RotMat = [math.radians(-90.0),math.radians(y_rot),math.radians(0.0)]
			else:
				if self.Shear_ConnectTo in ['Flange']:
					if side in ['NS']:
						trans_z = -((self.Shear_PlateThickness + s.depth)/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
					else:
						trans_z = ((self.Shear_PlateThickness + s.depth)/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
					TransMat = [
					j*( (self.Shear_PlateWidth) + minus - washer_vt_shift),#j*( (self.Shear_PlateWidth)),#self.auto_minusdim()
					-self.Shear_TopOfPlate -washer_hz_shift,#self.EndPl_PlateWidthNS,
					trans_z,#self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
					]
					RotMat = [math.radians(0.0),math.radians(y_rot),math.radians(0.0)]
				else:
					if side in ['NS']:
						trans_y = -((s.bf + self.Shear_PlateThickness/2.0)  + (self.Shear_Tolerance/2.0) + washer_shift)
					else:
						trans_y = (self.Shear_PlateThickness/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
					TransMat = [
					j*((self.Shear_PlateWidth) + minus - washer_vt_shift),#j*((self.Shear_PlateWidth)),
					trans_y,#self.EndPl_PlateWidthNS,
					self.Shear_TopOfPlate +washer_hz_shift,#self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
					]
					RotMat = [math.radians(-90.0),math.radians(y_rot),math.radians(0.0)]
		else:
			if self.Shear_ConnectTo in ['Flange']:
				if side in ['NS']:
					trans_z = -((self.Shear_PlateThickness/2.0) + s.depth/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
				else:
					trans_z = ((self.Shear_PlateThickness/2.0) + s.depth/2.0  + (self.Shear_Tolerance/2.0) + washer_shift)
				TransMat = [
				j*( (self.Shear_PlateWidth) + minus - washer_vt_shift),#j*((self.Shear_PlateWidth)),#self.auto_minusdim()
				-self.Shear_TopOfPlate -washer_hz_shift,#self.EndPl_PlateWidthNS,
				trans_z,#self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
				]
				RotMat = [math.radians(0.0),math.radians(y_rot),math.radians(0.0)]
			else:
				if side in ['NS']:
					trans_y = -((s.bf + self.Shear_PlateThickness)/2.0 + (self.Shear_Tolerance/2.0) + washer_shift)
				else:
					trans_y = ((s.bf + self.Shear_PlateThickness)/2.0 + (self.Shear_Tolerance/2.0) + washer_shift)
				TransMat = [
				j*((self.Shear_PlateWidth) + minus - washer_vt_shift),#j*((self.Shear_PlateWidth)),
				trans_y,#self.EndPl_PlateWidthNS,
				self.Shear_TopOfPlate +washer_hz_shift,#self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
				]
				RotMat = [math.radians(-90.0),math.radians(y_rot),math.radians(0.0)]

	return TransMat, RotMat

def auto_Shear_TopOfPlate(self):
	if not self.lock_Shear_TopOfPlate:
		self.Shear_TopOfPlate = self.Shear_Vt2FrstHole - self.Shear_VtEdgeDistance

def auto_Shear_PlateLength(self):
	if not self.lock_Shear_PlateLength:
		self.Shear_PlateLength = self.Shear_VtEdgeDistance*2.0 - self.Shear_VtHoleSpacing_flt*(self.Shear_Rows - 1)

def AddBoltsShear(self, ns, fs, ns_w = None, fs_w = None):
	mb ,minus , stbk = getMin(self)
	s = Shape(mb.section_size)
	TransMat, RotMat = TransformBasedOnWebOrFlange(self, 'NS')
	j = -1 if self.End in ['Left'] else 1
	TransMat[0] = -j*stbk
	#TransMat[2] = self.EndPl_TopOfPlate
	if self.Shear_ConnectTo in ['Flange']:
		grip = s.depth + (self.Shear_PlateThickness*2.0) + (self.Shear_Tolerance)    
		TransMat[2] = TransMat[2] - (self.Shear_PlateThickness/2.0)
		TransMat[1] = 0.0
	else:
		grip = s.bf + (self.Shear_PlateThickness*2.0) + (self.Shear_Tolerance)
		TransMat[1] = TransMat[1] - (self.Shear_PlateThickness/2.0)
		TransMat[2] = 0.0
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	if self.Shear_ConnectTo in ['Flange']:
		basis = j*T.GetBasisVectorZ()
		basis_vt = -T.GetBasisVectorY()
		basis_hz = T.GetBasisVectorX()
	else:
		basis = j*T.GetBasisVectorZ()
		basis_vt = -T.GetBasisVectorY()
		basis_hz = T.GetBasisVectorX()
	if 'Slot' in self.Shear_HoleType and ns_w != None and fs_w != None:
		grip = grip + (self.auto_Shear_WasherPlateThickness()*2.0)

	t = T.t + basis_hz * (-self.Shear_MemEdgeDist) + basis_vt * self.Shear_Vt2FrstHole
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), basis_vt, 1.0, 0.5, color = (255,0,0)).Add()
	#NS Holes

	pt_bolts = pt = t
	if not self.Shear_SlotOnMember:
		pt_bolts = pt_bolts - basis*self.auto_Shear_WasherPlateThickness() 
	for row in range(self.Shear_Rows):
		for col in range(self.Shear_Columns):
			pt_curr = pt_bolts - basis_hz * self.Shear_HzHoleSpacing*col + basis_vt * self.Shear_VtHoleSpacing*row
			#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pt_curr), basis, grip, 0.25, color = (255,255,255)).Add()
			AddABoltShear(self,basis,pt_curr, grip)
	AddHoles(self,ns,pt)
	OFFSET = self.Shear_PlateThickness
	if 'Slot' in self.Shear_HoleType and ns_w != None and fs_w != None:
		OFFSET = self.auto_Shear_WasherPlateThickness()*2.0#0.375
	AddHoles(self,fs,pt+basis*(grip - OFFSET ))
	AddHolesMain(self,pt+basis*(self.Shear_PlateThickness + (self.Shear_Tolerance/2.0)),'NS')
	AddHolesMain(self,pt+basis*(grip - self.Shear_PlateThickness - (self.Shear_Tolerance/2.0)),'FS')
	if not self.Shear_SlotOnMember and 'Slot' in self.Shear_HoleType:
		if ns_w != None:
			AddHolesWasher(self,ns_w,pt - basis*(self.auto_Shear_WasherPlateThickness()))
		if fs_w != None:
			AddHolesWasher(self,fs_w,pt+basis*(grip - self.auto_Shear_WasherPlateThickness()))

def AddABoltShear(self,basis,pt,grip):
	pt2 = pt + basis * grip

	bolt1 = BoltDP()
	bolt1.HeadPoint = Point(pt)
	bolt1.NutPoint = Point(pt2)
	bolt1.Member = Member(self.member_number)
	bolt1.Diameter = dim(self.Shear_BoltDiameter)
	bolt1.Length = boltLength(self,grip,self.Shear_BoltDiameter)
	#bolt1.Direction = "Out"
	bolt1.BoltType = 'A325N'
	bolt1.Grip = grip
	bolt1.ShowWindow = "No"
	bolt1.SurfaceFinish = "Black"
	bolt1.SuppressWarnings = "Yes"
	#bolt1.IsFieldBolt = True
	bolt1.PrimaryNutType = 'Heavy hex'
	#bolt1.PrimaryNutGrade = "F436"
	#bolt1.SecondaryNutType = "None"
	#bolt1.SecondaryNutGrade = "None"
	bolt1.PrimaryNutWasher.TypeDescription = "Hardened"
	bolt1.PrimaryNutWasher.GradeDescription = "F436"
	bolt1.Boltless = "No"
	bolt1.IsTensionControl = "No" if not bolt1.BoltType in ["F1852N","F1852SC","F1852X","F2280N","F2280SC","F2280X"] else "Yes"
	#bolt1.Direction = getattr(self, 'BoltDirection_')
	bolt1.AddPointToPoint()

def AddHoles(self, mat, pt):
	h = HoleDP()
	if self.End in ['Left']:
		locate = "Below Left"
		 
	else:
		locate = "Above Left"
	h.SpacingX = float(self.Shear_HzHoleSpacing) 
	h.SpacingY = float(self.Shear_VtHoleSpacing) 
	h.Rows = int(self.Shear_Rows)
	h.Columns = int(self.Shear_Columns) 
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
	h.pt1 = Point(Point3D(pt))
	#h.MaterialFace = "Web FS" if self.MemberLLV() else "Top Face" 
	h.Material = [mat,]
	h.ReferenceOffsetX = 0.0
	h.ReferenceOffsetY = 0.0
	h.Locate =  locate 
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(h.pt1),BT.Mem_X(self,self.member_number), 1.0, 0.5).Add()#RED
	h.HoleType = self.Shear_HoleType
	h.GroupRotation = 0
	h.Matchable = "Yes"
	h.BoltDiameter = dim(self.Shear_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
	h.Diameter = h.CalculateHoleSize()
	h.ShowWindow = "No"
	h.ShouldBeValid = "Yes"
	if 'Slot' in self.Shear_HoleType:
		if self.Shear_SlotOnMember:
			h.HoleType = 'Standard Round'
		else:
			h.SlotRotation = self.auto_Shear_slotRotation()
			h.SlotLength = self.auto_Shear_slotLength()
	if True:
		h.Create()
		return h

def AddHolesMain(self, pt, side = 'NS'):
	mat = DE.NextMainMaterialOfMember(self.member_number)
	if mat != None:
		#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
		h = HoleDP()
		if self.End in ['Left']:
			if side in ['FS']:
				locate = "Below Right" 
			else:
				locate = "Above Right" 
		else:
			if side in ['FS']:
				locate = "Below Left" #right
			else:
				locate = "Above Left"
		h.SpacingX = float(self.Shear_HzHoleSpacing) 
		h.SpacingY = float(self.Shear_VtHoleSpacing)
		h.Rows = int(self.Shear_Rows)
		h.Columns = int(self.Shear_Columns)
		h.pt1 = Point(Point3D(pt))
		#h.MaterialFace = "Web FS" if self.MemberLLV() else "Top Face" 
		h.Material = [mat,]
		h.ReferenceOffsetX = 0.0
		h.ReferenceOffsetY = 0.0
		h.Locate =  locate
		#BT.addRndBarProxy(self, Member(self.member_number), Point3D(h.pt1),BT.Mem_X(self,self.member_number), 1.0, 0.5).Add()#RED
		h.HoleType = self.Shear_HoleType
		h.GroupRotation = 0
		h.Matchable = "Yes"
		h.BothSides = "No"
		h.BoltDiameter = dim(self.Shear_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
		h.Diameter = h.CalculateHoleSize()
		h.ShowWindow = "No"
		h.ShouldBeValid = "Yes"
		if 'Slot' in self.Shear_HoleType:
			if not self.Shear_SlotOnMember:
				h.HoleType = 'Standard Round'
			else:
				h.SlotRotation = self.auto_Shear_slotRotation()
				h.SlotLength = self.auto_Shear_slotLength()
		if True:
			h.Create()
			return h

def AddHolesWasher(self, mat, pt):
	h = HoleDP()
	if self.End in ['Left']:
		locate = "Below Left"
		 
	else:
		locate = "Above Left"
	h.SpacingX = float(self.Shear_HzHoleSpacing) 
	h.SpacingY = float(self.Shear_VtHoleSpacing) 
	h.Rows = int(self.Shear_Rows)
	h.Columns = int(self.Shear_Columns) 
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
	h.pt1 = Point(Point3D(pt))
	#h.MaterialFace = "Web FS" if self.MemberLLV() else "Top Face" 
	h.Material = [mat,]
	h.ReferenceOffsetX = 0.0
	h.ReferenceOffsetY = 0.0
	h.Locate =  locate 
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(h.pt1),BT.Mem_X(self,self.member_number), 1.0, 0.5).Add()#RED
	h.HoleType = self.Shear_HoleType
	h.GroupRotation = 0
	h.Matchable = "Yes"
	h.BoltDiameter = dim(self.Shear_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
	h.Diameter = h.CalculateHoleSize()
	h.ShowWindow = "No"
	h.ShouldBeValid = "Yes"
	h.HoleType = 'Standard Round'
	if True:
		h.Create()
		return h

def LayoutPoints(self, T, mb ,minus , stbk):
	s = Shape(mb.section_size)
	length = s.depth
	height = s.bf
	pairs = []
	j = 1 if self.End in ['Right'] else -1
	#mem_len = mb.MemberLenght() if self.End in ['Right'] else 0.0
	if s.mtrl_type in ['Tube']:
		pt = Point3D(T.t) #+ T.GetBasisVectorX() *  ((j* (minus)))

		pairs = []

		pairs.append((Point3D(pt) + (T.GetBasisVectorX()*0.005) + (T.GetBasisVectorZ() * -self.Shear_PlateThickness/2.0),Point3D(pt)+ (T.GetBasisVectorZ() * -self.Shear_PlateThickness/2.0) + (T.GetBasisVectorY() * -self.Shear_PlateLength)))
		pairs.append((Point3D(pt) + (T.GetBasisVectorX()*0.005) + (T.GetBasisVectorZ() * self.Shear_PlateThickness/2.0),Point3D(pt)+ (T.GetBasisVectorZ() * self.Shear_PlateThickness/2.0) + (T.GetBasisVectorY() * -self.Shear_PlateLength)))
		
		#(Point3D(pt),Point3D(pt) + T.GetBasisVectorY() *10.0),
		#(Point3D(T.t),Point3D(T.t) + T.GetBasisVectorZ() *10.0)
		
	return pairs

def addLayoutWeld(self, mtrl, side,aux_mtrl):
	mb ,minus , stbk = getMin(self)
	if getattr(self,'Shear_'+side+'AttachToSuppMem') and getattr(self,'Connection') not in ['End Plate Plus Shear']:
		minus = getattr(self,'SuppMem_Thickness')
	s = Shape(mb.section_size)
	TransMat, RotMat = TransformBasedOnWebOrFlange(self, side)
	j = -1 if self.End in ['Left'] else 1
	TransMat[0] = TransMat[0]+ (j*self.Shear_PlateWidth)
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	for pair in LayoutPoints(self, T, mb ,minus , stbk):#((pt2,pt3))
		layout = Layout3D.Layout3D()
		for pt in list(pair):
			layout.add_node(pt,.5)
		layout.set_depth_vectors(depthvector(self,pair[0],pair[1]), True)
		#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pair[0]),T.GetBasisVectorZ(), 5.0, 0.5, pt2 = Point3D(pair[1]),color = (255,0,0) ).Add()
		wl = Weld()
		wl.Length = self.Shear_PlateThickness + 0.1
		#wl.WeldTo = [aux_mtrl]#aux_mtrl
		wl.Material = [mtrl]
		wl.Size = getattr(self,'Shear_'+side+'PrimaryWeldSize')
		wl.Type = getattr(self,'Shear_'+side+'PrimaryWeldType')
		wl.layout = layout
		wl.FieldWeld = 'No'
		wl.create()
#===============================================================================================================> start base plate

def TransformT(self, end = 'left', TransMat = [0.0,0.0,0.0], RotMat = [0.0,0.0,0.0]):
	j = -1 if self.End in ['Right'] else 1
	T = self.MemberMainMaterialXform()
	T = Transform3D(T.GetBasisVectorX(),T.GetBasisVectorY(),T.GetBasisVectorZ(),self.pt)
	T.Translate(Point3D(TransMat[0],TransMat[1],TransMat[2]))
	T.RotateX(RotMat[0])
	T.RotateY(RotMat[1])
	T.RotateZ(RotMat[2])
	#T.RotateYPost(90.0)#<-------------------------------HERE TESTER HERE
	return T

def depthvector(self,pt1,pt2):
	T = x3d.MemberTransform(pt1,pt2)
	return Point3D(pt2 + T.GetBasisVectorZ()*0.005)

def boltLength(self,grip,boltDia,washer = .177):
	boltNutThk = {"1/2":0.484375,"5/8":0.609375,"3/4":0.734375,"7/8":0.859375,"1":0.984375,"1 1/8": 1.109375,"1 1/4": 1.21875,"1 3/8": 1.34375,"1 1/2": 1.46875,"16": 0.6732283,"20": 0.8149606,"22": 0.9291339,"24": 0.9527559,"27": 1.086614,"30": 1.208661,"36": 1.440945}
	stick_through = 0.125
	return x_round(grip + washer + stick_through + boltNutThk[boltDia])

def x_round(x):
	return math.ceil(x*4)/4

def LocateAllowedMembers(self, side):
	from Transform3D import MemberTransform
	from JiTechAPI.Bounding import LocateMembers
	from sds2.obj import mb_from_mn
	mod = model.member(self.member_number)
	mb = mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	T = MemberTransform(Point3D(mod.ends[0].location),Point3D(mod.ends[1].location))
	T.RotateX(mb.rotation)#math.radians(0.0)
	trandict = {
	'NoLong':T.GetBasisVectorY()*s.depth/2.0,
	'NoShort':T.GetBasisVectorY()*s.short_depth/2.0,
	'YesLong':T.GetBasisVectorY()*s.depth/2.0,
	'YesShort':T.GetBasisVectorY()*s.depth/2.0,
	}
	isacceptabletype = lambda m: getattr(model.member(m),'custom_member_type') in ['CustomGirt']
	isacceptableRotation = lambda m: True
	i = 0 if self.End in ['Left'] else 1
	j = -1 if side in ['NS'] else 1
	pt = Point3D(mod.ends[i].location) + trandict[str(mb.centered)+str(mb.SideToStick)]*j
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pt), j*T.GetBasisVectorY(), 5.0, 0.25, color = (255,255,255)).Add()
	Box = HorizontalPoints(self,pt, T)
	arr = [m for m in LocateMembers(Box[0], Box[1], H = 1.0) if (isacceptabletype(m)) and isacceptableRotation(m)]
	if arr and arr != [] and getattr(self,'Connection') not in ['End Plate Plus Shear']:
		if not getattr(self,'lock_Shear_'+side+'SuppMem'):
			setattr(self,'Shear_'+side+'SuppMem',arr[-1])
		return arr[-1]
	else:
		if not getattr(self,'lock_Shear_'+side+'SuppMem'):
			setattr(self,'Shear_'+side+'SuppMem',0)
		return 0

''' the bounding box for the pourstop is too small to detected
by the normal left and right bounding box so this makes two new 
horizontal points on either end to make detection easier'''
def HorizontalPoints(self,pt, T):
	return [pt + (T.GetBasisVectorZ() * -1.0),pt + (T.GetBasisVectorZ() * 1.0)]

