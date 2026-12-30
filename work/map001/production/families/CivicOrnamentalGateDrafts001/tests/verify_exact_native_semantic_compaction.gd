extends SceneTree
func run()->void:
 var rows=[];var failures=[]
 for name in ["WillowbankSplayedGardenWing","FarnleyDoubleArchScreen"]:
  var p=load("res://civic-ornamental-gate-drafts/PF_URB_"+name+".tscn").instantiate();root.add_child(p)
  for tier in ["Near","Far"]:
   var q=p.exact_native_compaction_records[tier].duplicate(true);q["name"]=name;q["tier"]=tier
   if not q.accepted_exact_compaction:failures.append(name+tier+" original native attribute exactness optimization not satisfied")
   rows.append(q)
 var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"actual_rows":rows,"failures":failures,"scope":"Actual decoded full per-corner position, normal, UV0, tangent semantic bytes identical or fail-retain original. No visual or stock geometry claim."},"  "));f.close()
 print(rows)
 quit(int(not failures.is_empty()))
func _initialize()->void:call_deferred("run")
