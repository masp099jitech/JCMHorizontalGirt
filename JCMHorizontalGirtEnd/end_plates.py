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
              
def AddConnection(self):
	self.EndPl_VtEdgeDistance = float(self.EndPl_VtEdgeDistance_flt)
	self.EndPl_TopOfPlate = float(self.EndPl_TopOfPlate_flt)
	self.EndPl_PlateDepth = float(self.EndPl_PlateDepth_flt)
	self.EndPl_Vt2FrstHole = float(self.EndPl_Vt2FrstHole_flt)
	self.EndPl_VtHoleSpacing = float(self.EndPl_VtHoleSpacing_flt)
	self.EndPl_HzEdgeDistNS = float(self.EndPl_HzEdgeDistNS_flt)
	self.EndPl_HzEdgeDistFS = float(self.EndPl_HzEdgeDistFS_flt)
	self.EndPl_BottomEdgeDistance = float(self.EndPl_BottomEdgeDistance_flt)
	auto_EndPl_TopOfPlate(self)
	self.pt = Point3D(model.member(self.member_number).ends[self.Endid].location)
	self.T = Transform3D(BT.Mem_X(self,self.member_number) ,BT.Mem_Y(self,self.member_number),BT.Mem_Z(self,self.member_number),self.pt)

	rp = RectPlate()
	rp.Member = self.member_number
	rp.Point1 = self.pt 
	rp.Point2 = self.pt + (self.T.GetBasisVectorX() * (self.auto_EndPl_PlateDepth()))
	rp.MaterialGrade = 'A572-50'
	rp.Width =  self.auto_EndPl_PlateWidth()
	rp.Thickness =  self.auto_EndPl_PlateThickness()
	rp.MaterialOriginPoint =  "Center"
	rp.MaterialType =  "Plate"
	rp.WorkpointSlopeDistance = rp.Point1.Distance(rp.Point2)
	rp.MaterialColor3d = customcolors['component']
	TransMat, RotMat = TransformBasedOnMainMaterial(self)
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	rp.SetTransform(T)
	rp.Add()
	if self.Connection in ['End Plate']:
		addLayoutWeld(self,rp,DE.NextMainMaterialOfMember(self.member_number))
	AddBolts(self,rp, Point3D(T.t))
	return rp

def auto_EndPl_TopOfPlate(self):
	if not self.lock_EndPl_TopOfPlate:
		self.EndPl_TopOfPlate_flt = float(self.EndPl_Vt2FrstHole - self.EndPl_VtEdgeDistance)
		self.EndPl_TopOfPlate = float(self.EndPl_Vt2FrstHole - self.EndPl_VtEdgeDistance)

def TransformBasedOnMainMaterial(self):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	j = -1 if self.End in ['Right'] else 1
	TransMat = [0.0,0.0,0.0]
	RotMat = [0.0,0.0,0.0]
	if s.mtrl_type in ['Tube']:
		TransMat = [
		j*(self.auto_minusdim() + (self.auto_EndPl_PlateThickness()/2.0)),
		self.EndPl_PlateWidthNS,
		self.auto_EndPl_PlateDepth() + self.EndPl_TopOfPlate,
		]
		mb.auto_material_setback(end_str_up[self.Endid])
		RotMat = [math.radians(0.0),math.radians(90.0),math.radians(0.0)]
		
	return TransMat, RotMat

def TransformT(self, end = 'left', TransMat = [0.0,0.0,0.0], RotMat = [0.0,0.0,0.0], PT = None):
	if PT == None:
		PT = self.pt
	j = -1 if self.End in ['Right'] else 1
	T = self.MemberMainMaterialXform()
	T = Transform3D(T.GetBasisVectorX(),T.GetBasisVectorY(),T.GetBasisVectorZ(),PT)
	T.Translate(Point3D(TransMat[0],TransMat[1],TransMat[2]))
	T.RotateX(RotMat[0])
	T.RotateY(RotMat[1])
	T.RotateZ(RotMat[2])
	#T.RotateYPost(90.0)#<-------------------------------HERE TESTER HERE
	return T
 
def LayoutPoints(self, T):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	clip = self.auto_CornerClearance()
	length = s.depth
	height = s.bf
	pairs = []
	j = -1 if self.End in ['Right'] else 1
	mem_len = mb.MemberLenght()  if self.End in ['Right'] else 0.0
	centered_shift = height/2.0 if mb.centered in ['Yes'] else 0.0
	if s.mtrl_type in ['Tube']:
		pt = Point3D(T.t) + T.GetBasisVectorX() *  (mem_len + (j* (self.auto_minusdim() + self.EndPl_PlateThickness)) )
		mb.auto_material_setback(end_str_up[self.Endid])
		pt = pt - (T.GetBasisVectorZ() * ((length)/2.0)) + T.GetBasisVectorY() * (centered_shift)

		pairs = []

		pairs.append((Point3D(pt) + (T.GetBasisVectorX()*0.005) + (T.GetBasisVectorZ() * clip),Point3D(pt) + (T.GetBasisVectorZ() * (clip+(length-clip*2.0)))))
		if BottomFlangeWeb(self):
			pairs.append((Point3D(pt) + (T.GetBasisVectorX()*0.005) + (T.GetBasisVectorZ() * length) - (T.GetBasisVectorY() * clip),Point3D(pt) + (T.GetBasisVectorZ() * length) - T.GetBasisVectorY() * (clip+(height-clip*2.0))))
		if TopFlangeWeb(self):
			pairs.append((Point3D(pt) + (T.GetBasisVectorX()*0.005) - (T.GetBasisVectorY() * clip),Point3D(pt) - (T.GetBasisVectorY() * (clip+(height-clip*2.0)))))
		#FS long
		pairs.append((Point3D(pt) + (T.GetBasisVectorX()*0.005) - (T.GetBasisVectorY() * height) + (T.GetBasisVectorZ() * clip),Point3D(pt) - (T.GetBasisVectorY() * height) + T.GetBasisVectorZ() * (clip+(length-clip*2.0))))
		#(Point3D(pt),Point3D(pt) + T.GetBasisVectorY() *10.0),
		#(Point3D(T.t),Point3D(T.t) + T.GetBasisVectorZ() *10.0)
		
	return pairs

def addLayoutWeld(self, mtrl, aux_mtrl):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	T = mb.TransformT()
	for pair in LayoutPoints(self, T):#((pt2,pt3))
		layout = Layout3D.Layout3D()
		for pt in list(pair):
			layout.add_node(pt,.5)
		layout.set_depth_vectors(depthvector(self,pair[0],pair[1]), True)
		#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pair[0]),T.GetBasisVectorZ(), 5.0, 0.5, pt2 = Point3D(pair[1]),color = (255,0,0) ).Add()
		wl = Weld()
		wl.Length = self.auto_EndPl_PlateThickness() + 0.1
		wl.WeldTo = [mtrl]
		wl.Material = [aux_mtrl]
		wl.Size = self.EndPl_WeldSize
		wl.Type = 'Square groove' if s.mtrl_type in ['Tube'] else 'Fillet'#self.ClosurePlWeldType 
		wl.layout = layout
		wl.FieldWeld = 'No'
		wl.create()

def depthvector(self,pt1,pt2):
	T = x3d.MemberTransform(pt1,pt2)
	return Point3D(pt2 + T.GetBasisVectorZ()*0.005)


def weld_Add(self,mtrl,aux_mtrl):
	wl = Weld()
	wl.Length = self.auto_EndPl_PlateThickness() + 0.1
	wl.WeldTo = [mtrl]
	wl.Material = [aux_mtrl]
	wl.Size = self.EndPl_WeldSize
	wl.Type = 'Fillet'#self.ClosurePlWeldType
	#wl.LeftSetback = getattr(self,prefix+"_LeftSetback")
	#wl.RightSetback = getattr(self,prefix+"_RightSetback")
	#wl.FieldWeld = getattr(self,prefix+"_FieldWeld")
	#wl.GrooveAngle = getattr(self,prefix+"_GrooveAngle")
	#if "Yes" in getattr(self,prefix+"_FilletBackUpWeld") and getattr(self,prefix+"_WeldType") in ['Square groove']:
	#    wl.arrow_fillet_back = "Yes" 
	wl.create()

def AddHolesK(self, mat, pt, side ='NS'):
	j = -1 if self.End in ['Right'] else 1
	TransMat, RotMat = TransformBasedOnMainMaterial(self)
	TransMat[1] = 0.0
	TransMat[0] = TransMat[0] + j*self.auto_EndPl_PlateThickness()/2.0#TransMat[0] + TransMat[0] 
	TransMat[2] = self.EndPl_TopOfPlate
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
	h = HoleDP()
	h.pt1 = Point(Point3D(T.t))
	#h.MaterialFace = "Web FS" if self.MemberLLV() else "Top Face" 
	h.Material = [mat,]
	h.ReferenceOffsetX = self.EndPl_VtEdgeDistance
	h.ReferenceOffsetY = self.EndPl_GageNS
	h.Columns = int(self.EndPl_Rows)
	h.Rows = int(getattr(self,'EndPl_Columns'+side))
	h.SpacingX = float(self.EndPl_VtHoleSpacing) 
	h.SpacingY = float(self.EndPl_HzHoleSpacing) 
	h.Locate =  "Above Left" 
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(h.pt1),BT.Mem_X(self,self.member_number), 1.0, 0.5).Add()#RED
	h.HoleType = self.EndPl_HoleType
	h.GroupRotation = 0
	h.Matchable = "Yes"
	h.BoltDiameter = dim(self.EndPl_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
	h.Diameter = h.CalculateHoleSize()
	h.ShowWindow = "No"
	h.ShouldBeValid = "Yes"
	if 'Slot' in self.EndPl_HoleType:
		h.SlotRotation = self.auto_EndPl_slotRotation()
		h.SlotLength = self.auto_EndPl_slotLength()
	if True:
		h.Create()
		return h

def AddHolesL(self, mat, pt, side = 'FS'):
	j = -1 if self.End in ['Right'] else 1
	TransMat, RotMat = TransformBasedOnMainMaterial(self)
	TransMat[1] = 0.0
	TransMat[0] = TransMat[0] + j*self.auto_EndPl_PlateThickness()/2.0#TransMat[0] + TransMat[0] 
	TransMat[2] = self.EndPl_TopOfPlate
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
	h = HoleDP()
	h.pt1 = Point(Point3D(T.t))
	#h.MaterialFace = "Web FS" if self.MemberLLV() else "Top Face" 
	h.Material = [mat,]
	h.ReferenceOffsetX = self.EndPl_VtEdgeDistance
	h.ReferenceOffsetY = self.EndPl_GageFS
	h.Columns = int(self.EndPl_Rows)
	h.Rows = int(getattr(self,'EndPl_Columns'+side))
	h.SpacingX = float(self.EndPl_VtHoleSpacing) 
	h.SpacingY = float(self.EndPl_HzHoleSpacing) 
	h.Locate =  "Below Left" 
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(h.pt1),BT.Mem_X(self,self.member_number), 1.0, 0.5).Add()#RED
	h.HoleType = self.EndPl_HoleType
	h.GroupRotation = 0
	h.Matchable = "Yes"
	h.BoltDiameter = dim(self.EndPl_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
	h.Diameter = h.CalculateHoleSize()
	h.ShowWindow = "No"
	h.ShouldBeValid = "Yes"
	if 'Slot' in self.EndPl_HoleType:
		h.SlotRotation = self.auto_EndPl_slotRotation()
		h.SlotLength = self.auto_EndPl_slotLength()
	if True:
		h.Create()
		return h

def AddBolts(self,mat,pt):
	j = -1 if self.End in ['Right'] else 1
	TransMat, RotMat = TransformBasedOnMainMaterial(self)
	TransMat[1] = 0.0
	TransMat[0] = TransMat[0] + j*self.auto_EndPl_PlateThickness()/2.0#TransMat[0] + TransMat[0] 
	TransMat[2] = self.EndPl_TopOfPlate
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat)
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
	#NS Holes
	if self.EndPl_AddNS not in ['None']:
		AddHolesK(self, mat, Point3D(pt),'NS')
		if self.EndPl_AddNS not in ['Hole(s) Only']:
			pt_NS = T.t + T.GetBasisVectorY()*self.EndPl_GageNS - T.GetBasisVectorX() * self.EndPl_VtEdgeDistance
			washer_thick = 0.0
			if 'Slot' in self.EndPl_HoleType:
				washer_thick = self.auto_EndPl_WasherPlateThickness('NS')
				AddWasherPlates(self,pt_NS, 'NS')
				pt_NS = pt_NS + T.GetBasisVectorZ()*(j*washer_thick)
			for row in range(self.EndPl_Rows):
				for col in range(getattr(self,'EndPl_Columns'+'NS')):
					pt_NS_curr = pt_NS + T.GetBasisVectorY() * self.EndPl_HzHoleSpacing*col - T.GetBasisVectorX() * self.EndPl_VtHoleSpacing*row
					#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pt_NS_curr), T.GetBasisVectorY(), 5.0, 0.5, color = (255,0,0)).Add()
					AddABolt(self,T,pt_NS_curr, washer_thick, 'NS')
		
	#FS Holes
	if self.EndPl_AddFS not in ['None']:
		AddHolesL(self, mat, Point3D(pt), 'FS')
		if self.EndPl_AddFS not in ['Hole(s) Only']:
			pt_FS = T.t - T.GetBasisVectorY()*self.EndPl_GageFS - T.GetBasisVectorX() * self.EndPl_VtEdgeDistance
			washer_thick = 0.0
			if 'Slot' in self.EndPl_HoleType:
				washer_thick = self.auto_EndPl_WasherPlateThickness('FS')
				AddWasherPlates(self,pt_FS, 'FS')
				pt_FS = pt_FS + T.GetBasisVectorZ()*(j*washer_thick)
			for row in range(self.EndPl_Rows):
				for col in range(getattr(self,'EndPl_Columns'+'FS')):
					pt_FS_curr = pt_FS - T.GetBasisVectorY() * self.EndPl_HzHoleSpacing*col - T.GetBasisVectorX() * self.EndPl_VtHoleSpacing*row
					#BT.addRndBarProxy(self, Member(self.member_number), Point3D(pt_FS_curr), T.GetBasisVectorY(), 5.0, 0.5, color = (255,0,0)).Add()
					AddABolt(self,T,pt_FS_curr, washer_thick, 'FS')
	


def AddABolt(self,T,pt, washer_thick, side = 'NS'):
	j = 1 if self.End in ['Left'] else -1
	pt2 = pt - T.GetBasisVectorZ()*self.EndPl_PlateThickness*j

	grip = self.EndPl_AddGrip + self.EndPl_PlateThickness + washer_thick
	bolt1 = BoltDP()
	bolt1.HeadPoint = Point(pt)
	bolt1.NutPoint = Point(pt2)
	bolt1.Member = Member(self.member_number)
	bolt1.Diameter = dim(self.EndPl_BoltDiameter)
	#bolt1.Direction = "Out"
	bolt1.BoltType = self.EndPl_BoltType
	bolt1.ShowWindow = "No"
	bolt1.SurfaceFinish = "Black"
	bolt1.SuppressWarnings = "Yes"
	#bolt1.IsFieldBolt = True
	if getattr(self,'EndPl_Add'+side) in ['Anchor']:
		bolt1.PrimaryNutType = 'None'
		bolt1.PrimaryNutWasher.Type = "None"
		bolt1.Length = getattr(self,'EndPl_BoltLength'+side)
		bolt1.PrimaryHeadWasher.Type = "None"
		bolt1.IsFieldBolt = "Field"
	else:
		bolt1.Grip = grip
		bolt1.Length =  boltLength(self,grip,self.EndPl_BoltDiameter, side = side)
		bolt1.PrimaryNutType = 'Heavy hex'
		#bolt1.PrimaryNutGrade = "F436"
		#bolt1.SecondaryNutType = "None"
		#bolt1.SecondaryNutGrade = "None"
		bolt1.PrimaryNutWasher.Type = "Hardened"
		bolt1.PrimaryNutWasher.GradeDescription = "F436"
		bolt1.IsFieldBolt = "Shop"
	bolt1.Boltless = "No"
	bolt1.IsTensionControl = "No" if not bolt1.BoltType in ["F1852N","F1852SC","F1852X","F2280N","F2280SC","F2280X"] else "Yes"
	#bolt1.Direction = getattr(self, 'BoltDirection_')
	bolt1.AddPointToPoint()

def boltLength(self,grip,boltDia,washer = .177, side = 'NS'):
	boltNutThk = {"1/2":0.484375,"5/8":0.609375,"3/4":0.734375,"7/8":0.859375,"1":0.984375,"1 1/8": 1.109375,"1 1/4": 1.21875,"1 3/8": 1.34375,"1 1/2": 1.46875,"16": 0.6732283,"20": 0.8149606,"22": 0.9291339,"24": 0.9527559,"27": 1.086614,"30": 1.208661,"36": 1.440945}
	from job import Job
	j = Job()
	stick_through = j.bolt_min_stick_thru
	return x_round(grip + washer + stick_through + boltNutThk[boltDia])

def x_round(x):
	return math.ceil(x*4)/4

def TopFlangeWeb(self):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	if mb.SideToStick in ['Long'] or mb.centered in ['Yes']:
		if self.EndPl_TopOfPlate > -s.depth/2.0:
			return False
	else:
		if self.EndPl_TopOfPlate > 0.0:
			return False
	return True

def BottomFlangeWeb(self):
	mb = obj.mb_from_mn(self.member_number)
	s = Shape(mb.section_size)
	if mb.SideToStick in ['Long'] or mb.centered in ['Yes']:
		if s.depth/2.0 - self.EndPl_TopOfPlate > self.EndPl_PlateDepth:
			return False
	else:
		if s.depth - self.EndPl_TopOfPlate > self.EndPl_PlateDepth:
			return False
	return True

def AddWasherPlates(self, pt, side = 'NS'):
	TransMat, RotMat = TransformBasedOnMainMaterial(self)
	thick = self.auto_EndPl_WasherPlateThickness(side)
	width = self.auto_EndPl_WasherPlateLenght(side)
	length = self.auto_EndPl_WasherPlateWidth(side)
	ns_offset = 0.0 if side in ['FS'] else width
	thick_offset = thick/2.0
	j = -1 if self.End in ['Right'] else 1
	i = 1 if side in ['FS'] else -1

	z = -((self.EndPl_VtHoleSpacing * (self.EndPl_Rows - 1))/2.0 + (length/2.0))
	y = (((self.EndPl_HzHoleSpacing * (getattr(self,'EndPl_Columns'+side) - 1)))/2.0 - (width/2.0))
	TransMat = [j*thick_offset,ns_offset - (y*i),-z]
	T = TransformT(self,TransMat=TransMat,RotMat = RotMat, PT = pt)
	rp = RectPlate()
	rp.Member = self.member_number
	rp.Point1 = self.pt 
	rp.Point2 = self.pt + (self.T.GetBasisVectorX() * (length))
	rp.MaterialGrade = 'A572-50'
	rp.Width = width
	rp.Thickness = thick
	rp.MaterialOriginPoint =  "Center"
	rp.MaterialType =  "Plate"
	rp.WorkpointSlopeDistance = rp.Point1.Distance(rp.Point2)
	rp.MaterialColor3d = (240, 123, 108)
	from fab import Fabricator
	f = Fabricator()
	lst = f.user_route("REMARKS")
	lst = [] if lst == None else lst
	if 'WIRE TO SHIP' in lst:
		rp.mtrl_route4 = 'WIRE TO SHIP'
	
	rp.SetTransform(T)
	rp.Add()
	AddHolesWasher(self,rp,pt + T.GetBasisVectorZ()*j*thick,side)
	return rp

def AddHolesWasher(self, mat, pt, side):
	j = -1 if self.End in ['Right'] else 1
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(T.t), T.GetBasisVectorX(), 5.0, 0.5, color = (255,0,0)).Add()
	h = HoleDP()
	h.pt1 = Point(Point3D(pt))
	#h.MaterialFace = "Web FS" if self.MemberLLV() else "Top Face" 
	h.Material = [mat,]
	#h.ReferenceOffsetX = self.EndPl_VtEdgeDistance
	#h.ReferenceOffsetY = getattr(self,'EndPl_Gage'+side)
	h.Columns = int(self.EndPl_Rows)
	h.Rows = int(getattr(self,'EndPl_Columns'+side))
	h.SpacingX = float(self.EndPl_VtHoleSpacing) 
	h.SpacingY = float(self.EndPl_HzHoleSpacing) 
	h.Locate =  "Above Left" if side in ['NS'] else "Below Left"
	#BT.addRndBarProxy(self, Member(self.member_number), Point3D(h.pt1),BT.Mem_X(self,self.member_number), 1.0, 0.5).Add()#RED
	h.HoleType = 'Standard Round'#self.EndPl_HoleType
	h.GroupRotation = 0
	h.Matchable = "Yes"
	h.BoltDiameter = dim(self.EndPl_BoltDiameter) #self.string_to_float(getattr(self, "K_BoltDiameter"))
	h.Diameter = h.CalculateHoleSize()
	h.ShowWindow = "No"
	h.ShouldBeValid = "Yes"
	if True:
		h.Create()
		return h