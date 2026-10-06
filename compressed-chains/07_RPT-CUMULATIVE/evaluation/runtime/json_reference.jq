def location_exists($p):
  if ($p|length)==0 then true
  else getpath($p[0:-1]) as $parent | $p[-1] as $key |
    if ($parent|type)=="object" and ($key|type)=="string" then ($parent|has($key))
    elif ($parent|type)=="array" and ($key|type)=="number" then
      ($key|floor)==$key and $key>=(-($parent|length)) and $key<($parent|length)
    else false end end;
[EXPR] as $values |
if ($values|length)!=1 then empty
elif $values[0]!=null then $values[0]
else [try path(EXPR) catch empty] as $locations |
  if ($locations|length)==1 and location_exists($locations[0]) then null else empty end
end
