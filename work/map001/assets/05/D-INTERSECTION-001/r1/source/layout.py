"""Calver Yard native assembly instructions, x,forward meters and Godot Y yaw; turn bodies are original core geometry. Full runs use existing resource instances, not duplicated here."""
from math import pi
FULL=[('West%02d'%i,0.,4.*i,pi)for i in range(1,5)]+[('BranchLower',12.,4.,-pi/2),('BranchUpper',16.,12.,pi/2)]
SHORT=[('South',8.,0.,0.),('North',8.,14.5,0.),('BranchLower',10.5,4.,-pi/2),('BranchUpper',12.,12.,pi/2)]
PORTS=[('South',4.,0.,pi),('North',4.,16.,0.),('East',16.,8.,-pi/2)]
