
using System;
using System.IO;
using System.Text;
using System.Reflection;
using System.Collections;
using System.Collections.Generic;
using System.Web.Script.Serialization;
using System.Security.Cryptography;
using A=G2OriginAuthorityV6;
public static class SuffixMemoryAudit {
 static readonly JavaScriptSerializer Json=new JavaScriptSerializer();
 static readonly Type AT=typeof(A);static readonly BindingFlags Private=BindingFlags.NonPublic|BindingFlags.Static;
 static void Need(bool ok,string label){if(!ok)throw new InvalidOperationException(label);}
 static void Set(string name,object value){AT.GetField(name,Private).SetValue(null,value);}
 static void Load(A.Result r,int prefixCount,string path){AT.GetProperty("LastResult").GetSetMethod(true).Invoke(null,new object[]{r});Set("PrefixCallsAtSeal",prefixCount);Set("PrefixPhysicalPath",path);}
 static Dictionary<string,object> Obj(object v){return(Dictionary<string,object>)v;}
 static object[] Arr(object v){return(object[])v;}
 static bool Equal(object a,object b){
  if(a==null||b==null)return a==b;if(a is string||b is string||a is bool||b is bool)return a.Equals(b);
  var da=a as Dictionary<string,object>;var db=b as Dictionary<string,object>;if(da!=null||db!=null){if(da==null||db==null||da.Count!=db.Count)return false;foreach(var row in da){object value;if(!db.TryGetValue(row.Key,out value)||!Equal(row.Value,value))return false;}return true;}
  var aa=a as object[];var ab=b as object[];if(aa!=null||ab!=null){if(aa==null||ab==null||aa.Length!=ab.Length)return false;for(int i=0;i<aa.Length;i++)if(!Equal(aa[i],ab[i]))return false;return true;}
  return Convert.ToDecimal(a)==Convert.ToDecimal(b);
 }
 static string Hash(byte[] b){using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(b)).Replace("-","").ToLowerInvariant();}
 static string IssueBytes(string text){foreach(char c in text)Need(c<128,"ASCII_JSON_ONLY");Need(text.Length<=16384,"PACKET_CAP");return text;}
 static void Row(string name,bool ok,int bytes){Need(ok,name);Console.WriteLine("{\"case\":\""+name+"\",\"pass\":true,\"bytes\":"+bytes+",\"original_native_calls\":0}");}
 public static int Main(){
  const string PrefixPath=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ORIGIN_COMPONENT_V3_ROOT\ENTRY_RECEIPT.json";const string FinalPath=@"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ORIGIN_AUTHORITY_FINAL_ACTUAL_V3.json";
  byte[] pb=File.ReadAllBytes(PrefixPath),fb=File.ReadAllBytes(FinalPath);Need(Hash(pb)=="ab79d7246f7f724a43fc70b9e61947c9a9974dc1f6bfdcbe04a6e45e60949536"&&Hash(fb)=="b512612c304b9deb3939c4d07995db0c348416a3b02fd7f3b15560918912ad09","INPUT_PINS");
  string ps=Encoding.UTF8.GetString(pb),fs=Encoding.UTF8.GetString(fb);var p=Obj(Json.DeserializeObject(ps));var expected=Obj(Json.DeserializeObject(fs));int count=Arr(p["NativeCalls"]).Length;
  var r=Json.Deserialize<A.Result>(fs);Load(r,count,PrefixPath);string text=IssueBytes(A.ReadFinalPacketJson());var packet=Obj(Json.DeserializeObject(text));Need((bool)packet["prefix_available"],"ACTUAL_PREFIX_AVAILABLE");Need((string)packet["prefix_sha256"]==Hash(pb),"ACTUAL_PREFIX_SHA");Need((string)packet["prefix_path"]==PrefixPath,"ACTUAL_PREFIX_PATH");
  object[] original=Arr(p["NativeCalls"]),all=Arr(expected["NativeCalls"]),suffix=Arr(packet["appended_calls"]);Need(original.Length+suffix.Length==all.Length,"EXACT_SUFFIX_LENGTH");
  for(int i=0;i<original.Length;i++)Need(Equal(original[i],all[i]),"UNCHANGED_PREFIX_CALL");for(int i=0;i<suffix.Length;i++)Need(Equal(suffix[i],all[original.Length+i]),"EXACT_APPENDED_CALL");
  foreach(var field in Obj(packet["final_fields"]))p[field.Key]=field.Value;var joined=new object[original.Length+suffix.Length];Array.Copy(original,joined,original.Length);Array.Copy(suffix,0,joined,original.Length,suffix.Length);p["NativeCalls"]=joined;
  Row("actual_V3_full_final_reconstructed",Equal(p,expected),text.Length);
  r.ReceiptReadback=false;Load(r,count,PrefixPath);text=IssueBytes(A.ReadFinalPacketJson());packet=Obj(Json.DeserializeObject(text));Row("missing_prefix_UNKNOWN_and_state_retained",(string)packet["state"]=="UNKNOWN_PREFIX_UNAVAILABLE"&&(bool)packet["full_state_retained_in_authority"]&&Arr(packet["appended_calls"]).Length==0,text.Length);
  r=Json.Deserialize<A.Result>(fs);Load(r,r.NativeCalls.Length+1,PrefixPath);text=IssueBytes(A.ReadFinalPacketJson());Row("bad_offset_UNKNOWN",(string)Obj(Json.DeserializeObject(text))["state"]=="UNKNOWN_SUFFIX_ENCODING",text.Length);
  Load(r,r.NativeCalls.Length-31,PrefixPath);text=IssueBytes(A.ReadFinalPacketJson());Row("31_late_calls_rejected",(string)Obj(Json.DeserializeObject(text))["state"]=="UNKNOWN_SUFFIX_ENCODING",text.Length);
  r=Json.Deserialize<A.Result>(fs);string units="\ud800\"\\\0\uffff";r.IssueCode=units;Load(r,count,PrefixPath);text=IssueBytes(A.ReadFinalPacketJson());packet=Obj(Json.DeserializeObject(text));Row("unpaired_UTF16_UNKNOWN_object_retained",(string)packet["state"]=="UNKNOWN_SUFFIX_ENCODING"&&r.IssueCode==units,text.Length);
  units="\ud83d\ude00\"\\\0\uffff";r.IssueCode=units;text=IssueBytes(A.ReadFinalPacketJson());packet=Obj(Json.DeserializeObject(text));Row("valid_UTF16_units_lossless",(string)Obj(packet["final_fields"])["IssueCode"]==units,text.Length);
  r.IssueCode=new string('\uffff',20000);text=IssueBytes(A.ReadFinalPacketJson());packet=Obj(Json.DeserializeObject(text));Row("oversize_UNKNOWN_original_object_retained",(string)packet["state"]=="UNKNOWN_SUFFIX_ENCODING"&&r.IssueCode.Length==20000&&AT.GetField("ProjectionFailure",Private).GetValue(null)!=null,text.Length);
  var handles=(IList)AT.GetField("Handles",Private).GetValue(null);var slot=new A.Slot();slot.Value=new IntPtr(99);slot.Issued=true;slot.Closed=false;handles.Add(slot);var guard=AT.GetMethod("NoUnknownCloseSlots",Private);
  Row("unknown_close_blocks_seal",!(bool)guard.Invoke(null,null),0);slot.Closed=true;Row("confirmed_close_can_seal",(bool)guard.Invoke(null,null),0);handles.Clear();
  r=Json.Deserialize<A.Result>(fs);foreach(var field in typeof(A.Result).GetFields(BindingFlags.Instance|BindingFlags.Public)){
   if(field.FieldType==typeof(bool))field.SetValue(r,false);else if(field.FieldType==typeof(int))field.SetValue(r,int.MinValue);else if(field.FieldType==typeof(uint))field.SetValue(r,uint.MaxValue);else if(field.FieldType==typeof(ulong))field.SetValue(r,ulong.MaxValue);
   else if(field.FieldType==typeof(string)){string name=field.Name;int n=name.Contains("Sha")?64:name.Contains("FileId")||name.EndsWith("Id")?48:name.Contains("Created")||name.Contains("Exited")||name.Contains("Qpc")||name.Contains("Slot")?20:name=="Issue"||name=="IssueCode"?256:200;field.SetValue(r,new string(name=="Issue"||name=="IssueCode"?'\uffff':'A',n));}
  }
  r.PrefixReceiptSha=new string('f',64);r.PrefixReceiptId=new string('e',48);r.ReceiptReadback=r.ReceiptCloseReturned=r.SourceLeaseClosesReturned=true;
  r.NativeCalls=new A.Call[count+30];for(int i=0;i<r.NativeCalls.Length;i++)r.NativeCalls[i]=new A.Call{Api=new string('A',64),Tail=false,Read=int.MaxValue,Write=int.MaxValue,Returned=ulong.MaxValue,Error=int.MinValue};
  Load(r,count,PrefixPath);text=IssueBytes(A.ReadFinalPacketJson());packet=Obj(Json.DeserializeObject(text));Row("broad_scalar_UTF16_and_30_call_box",(string)packet["state"]=="COMPLETE_PREFIX_AND_SUFFIX",text.Length);
  AT.GetProperty("LastResult").GetSetMethod(true).Invoke(null,new object[]{null});text=IssueBytes(A.ReadFinalPacketJson());packet=Obj(Json.DeserializeObject(text));Row("before_Run_no_full_state_claim",!(bool)packet["full_state_retained_in_authority"]&&(string)packet["state"]=="UNKNOWN_SUFFIX_ENCODING",text.Length);
  Need(((IList)AT.GetField("Calls",Private).GetValue(null)).Count==0,"ORIGINAL_NATIVE_CALLS_ZERO");Console.WriteLine("{\"cases_pass\":11,\"scope\":\"PURE_REPLAY_AND_TYPED_UPPER_STATES\",\"Root_S_P_starts\":0,\"Job_creates\":0,\"project_Win32_calls\":0,\"prefix_calls\":"+count+",\"actual_final_calls\":"+all.Length+",\"actual_appended_calls\":"+suffix.Length+"}");return 0;
 }
}
