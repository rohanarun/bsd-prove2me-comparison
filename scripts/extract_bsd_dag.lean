import Lean

/-!
# BSD / TauCeti Dependency DAG Extractor

Walks a loaded Lean 4 `Environment` to extract:
1. Module import edges (`G_mod`) for project modules.
2. Constant nodes (`theorem`, `definition`, `inductive`/`structure`/`abbrev`, `axiom`) and
   typed dependency edges (`type` vs. `value`) for declarations matching a configured prefix.
-/

namespace BsdDagExtractor

open Lean

def isProjectConstant (prefixes : Array Name) (n : Name) : Bool :=
  prefixes.any fun p => p.isPrefixOf n

def constKindString : ConstantInfo → String
  | .thmInfo _ => "theorem"
  | .defnInfo _ => "definition"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"
  | .axiomInfo _ => "axiom"
  | .quotInfo _ => "quotient"
  | .opaqueInfo _ => "opaque"

def collectExprConsts (e : Expr) : Array Name :=
  e.getUsedConstants

def jsonEscape (s : String) : String :=
  let s := s.replace "\\" "\\\\"
  let s := s.replace "\"" "\\\""
  let s := s.replace "\n" "\\n"
  s

def dumpDagJson (env : Environment) (prefixes : Array Name) : String := Id.run do
  let modNames := env.header.moduleNames
  let mut modLines : Array String := #[]
  for m in modNames do
    modLines := modLines.push s!"    \"{jsonEscape m.toString}\""

  let mut nodeLines : Array String := #[]
  let mut edgeLines : Array String := #[]

  for (name, cinfo) in env.constants.toList do
    if isProjectConstant prefixes name then
      let kindStr := constKindString cinfo
      let typeDeps := collectExprConsts cinfo.type
      let valDeps := match cinfo.value? with
        | some v => collectExprConsts v
        | none => #[]
      let modIdx := (env.getModuleIdxFor? name).getD 0
      let modName := modNames[modIdx]?.map toString |>.getD "<unknown>"
      nodeLines := nodeLines.push
        s!"    \{\"id\": \"{jsonEscape name.toString}\", \"kind\": \"{kindStr}\", \"module\": \"{jsonEscape modName}\"} "
      for d in typeDeps do
        edgeLines := edgeLines.push
          s!"    \{\"src\": \"{jsonEscape name.toString}\", \"dst\": \"{jsonEscape d.toString}\", \"site\": \"type\"} "
      for d in valDeps do
        edgeLines := edgeLines.push
          s!"    \{\"src\": \"{jsonEscape name.toString}\", \"dst\": \"{jsonEscape d.toString}\", \"site\": \"value\"} "

  let modsJson := String.intercalate ",\n" modLines.toList
  let nodesJson := String.intercalate ",\n" nodeLines.toList
  let edgesJson := String.intercalate ",\n" edgeLines.toList
  s!"\{\n  \"modules\": [\n{modsJson}\n  ],\n  \"nodes\": [\n{nodesJson}\n  ],\n  \"edges\": [\n{edgesJson}\n  ]\n}\n"

end BsdDagExtractor

open Lean BsdDagExtractor in
def main (args : List String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  let modArg := args.head?.getD "Lean"
  let modName := modArg.toName
  let prefixes : Array Name :=
    (args.drop 1).toArray.map String.toName
  let effectivePrefixes :=
    if prefixes.isEmpty then #[`TauCeti, `BirchSwinnertonDyer] else prefixes
  let env ← importModules #[{ module := modName }] {}
  IO.print (dumpDagJson env effectivePrefixes)
  return 0
