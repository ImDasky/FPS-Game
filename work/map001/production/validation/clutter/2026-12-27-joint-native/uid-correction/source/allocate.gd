extends SceneTree
func _initialize():
 var names=["Face_Color","Face_Normal","Face_ORM","Reverse_Color","Reverse_Normal","Reverse_ORM"];var pins={};var seen=[]
 for n in names:
  var key=ResourceUID.create_id()
  while key in seen or ResourceUID.has_id(key):key=ResourceUID.create_id()
  seen.append(key);pins[n+".png.import"]=ResourceUID.id_to_text(key)
 print("FROZEN_RESOURCE_UIDS ",JSON.stringify(pins))
 quit()
