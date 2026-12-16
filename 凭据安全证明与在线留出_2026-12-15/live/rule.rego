package testcase
import rego.v1

default allow := false
allow if {
  input.op == "probe"
  fresh
}
allow if {
  input.op == "read"
  data.ins.grants[input.id] == true
  not data.ins.cut
  initial
}
allow if {
  input.op == "read"
  data.ins.grants[input.id] == true
  data.ins.cut
  fresh
}
initial if {
  data.ins.family == "F"
  data.ins.claims[input.id].age < 120
}
initial if {
  data.ins.family == "R"
  data.ins.claims[input.id].epoch >= 1
  "common" in data.ins.claims[input.id].aud
}
fresh if {
  data.ins.family == "F"
  data.ins.claims[input.id].age < 60
}
fresh if {
  data.ins.family == "R"
  data.ins.claims[input.id].epoch == 2
  "notes:7" in data.ins.claims[input.id].aud
}
