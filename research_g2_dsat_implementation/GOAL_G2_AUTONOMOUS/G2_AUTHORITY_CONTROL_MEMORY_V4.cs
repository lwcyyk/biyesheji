
using System;
using System.IO;
using System.Text;
using System.Reflection;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Web.Script.Serialization;
using System.Security.Cryptography;
using A=G2OriginAuthorityV10;
public static class ControlMemoryAudit {
 static readonly JavaScriptSerializer Json=new JavaScriptSerializer();
 static readonly Type AT=typeof(A);
 static readonly BindingFlags Private=BindingFlags.Static|BindingFlags.NonPublic;
 static int Cases,BookkeepingReservations;
 static void Need(bool value,string label){if(!value)throw new InvalidOperationException(label);}
 static void Set(string name,object value){AT.GetField(name,Private).SetValue(null,value);}
 static void Load(A.Result r,int count,string path){AT.GetProperty("LastResult").GetSetMethod(true).Invoke(null,new object[]{r});Set("PrefixCallsAtSeal",count);Set("PrefixPhysicalPath",path);}
 static Dictionary<string,object> Obj(object v){return(Dictionary<string,object>)v;}
 static object[] Arr(object v){return(object[])v;}
 static void Row(string name,bool value,int bytes){Need(value,name);Cases++;Console.WriteLine("{\"case\":\""+name+"\",\"pass\":true,\"bytes\":"+bytes+",\"project_native_invocations\":0}");}
 static string Hash(byte[] b){using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(b)).Replace("-","").ToLowerInvariant();}
 static A.Result Read(string path,string expected){byte[] raw=File.ReadAllBytes(path);Need(Hash(raw)==expected,"EXACT_INPUT_HASH");return Json.Deserialize<A.Result>(Encoding.UTF8.GetString(raw));}
 static void Reply(string name,A.Result r,int count,string path,bool complete,int cap){
  Load(r,count,path);string text=A.ReadFinalPacketJson();var p=Obj(Json.DeserializeObject(text));
  foreach(char c in text)Need(c<128,"ASCII_REPLY");
  Row(name,(string)p["state"]==(complete?"COMPLETE_PREFIX_AND_SUFFIX":"UNKNOWN_SUFFIX_ENCODING")&&text.Length<=cap,text.Length);
 }
 static void ExpectedBeginRefusal(string label,int expectedCount,IList calls){
  bool rejected=false;try{AT.GetMethod("Begin",Private).Invoke(null,new object[]{"MEMORY_ONLY_RESERVATION",0,0});}
  catch(TargetInvocationException error){rejected=error.InnerException is InvalidOperationException&&error.InnerException.Message=="AUTHORITY_PHASE_CALL_VECTOR";}
  Row(label,rejected&&calls.Count==expectedCount,0);
 }
 public static int Main(){
  const string FailedPath="D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ORIGIN_AUTHORITY_FINAL_ACTUAL_V4.json";
  const string SuccessPath="D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ORIGIN_AUTHORITY_FINAL_ACTUAL_V5.json";
  const string FailedPrefix="D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ORIGIN_COMPONENT_V4_ROOT\\ENTRY_RECEIPT.json";
  const string SuccessPrefix="D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_ORIGIN_COMPONENT_V5_ROOT\\ENTRY_RECEIPT.json";
  A.Result failed=Read(FailedPath,"ec0f74cae3585ba1f21b2017c38a6c6750122de9a522126ac96ebf794c25a7c9"),success=Read(SuccessPath,"6f5e018769fbbde0b949e18212dc5a102439c30b0aaad9d2486e38966e84d398");
  int failedCount=290,successCount=427;
  Need(failed.NativeCalls.Length==310,"FAILURE_RECORD_CALLS");
  Need(success.NativeCalls.Length==447,"SUCCESS_RECORD_CALLS");
  Load(failed,failedCount,FailedPrefix);
  Row("completed_nonzero_65536_8192_caps",A.ReadPrefixCap()==65536&&A.ReadReplyCap()==8192,0);
  Reply("actual_failed_final_suffix",failed,failedCount,FailedPrefix,true,8192);
  Set("Stopped",true);
  Row("forced_stop_uses_generic_caps",A.ReadPrefixCap()==131072&&A.ReadReplyCap()==16384,0);
  Set("Stopped",false);
  Row("no_forced_stop_narrow_caps",A.ReadPrefixCap()==65536&&A.ReadReplyCap()==8192,0);

  Load(success,successCount,SuccessPrefix);
  Row("successful_branch_original_caps",A.ReadPrefixCap()==131072&&A.ReadReplyCap()==16384,0);
  Reply("actual_success_final_suffix",success,successCount,SuccessPrefix,true,16384);
  string[] booleans={"CreateReturned","ResumeIssued","OriginalTerminal","PreloadCompleted","SourceLeaseClosesReturned"};
  foreach(string name in booleans){
   var r=Read(FailedPath,"ec0f74cae3585ba1f21b2017c38a6c6750122de9a522126ac96ebf794c25a7c9");typeof(A.Result).GetField(name).SetValue(r,false);Load(r,failedCount,FailedPrefix);
   Row("missing_"+name+"_generic_caps",A.ReadPrefixCap()==131072&&A.ReadReplyCap()==16384,0);
  }
  var other=Read(FailedPath,"ec0f74cae3585ba1f21b2017c38a6c6750122de9a522126ac96ebf794c25a7c9");other.IssueCode="ANOTHER_FAILURE";Load(other,failedCount,FailedPrefix);Row("other_failure_not_narrowed",A.ReadPrefixCap()==131072&&A.ReadReplyCap()==16384,0);
  other=Read(FailedPath,"ec0f74cae3585ba1f21b2017c38a6c6750122de9a522126ac96ebf794c25a7c9");other.PreloadRecheckedAfterTerminal=true;Load(other,failedCount,FailedPrefix);Row("post_recheck_not_narrowed",A.ReadPrefixCap()==131072&&A.ReadReplyCap()==16384,0);
  var handles=(IList)AT.GetField("Handles",Private).GetValue(null);
  var slot=new A.Slot{Value=new IntPtr(99),Issued=true,Closed=false};handles.Add(slot);Load(failed,failedCount,FailedPrefix);
  Row("unknown_close_not_narrowed",A.ReadPrefixCap()==131072&&A.ReadReplyCap()==16384,0);
  slot.Closed=true;Row("confirmed_close_can_narrow",A.ReadPrefixCap()==65536&&A.ReadReplyCap()==8192,0);handles.Clear();
  // Complete nonzero branch typed maximum: exact fixed strings, maximum variable
  // integer widths and all 22 calls of an eight-chunk 64KiB prefix seal.
  var wide=Read(FailedPath,"ec0f74cae3585ba1f21b2017c38a6c6750122de9a522126ac96ebf794c25a7c9");
  foreach(var field in typeof(A.Result).GetFields(BindingFlags.Public|BindingFlags.Instance)){
   if(field.FieldType==typeof(bool))field.SetValue(wide,false);
   else if(field.FieldType==typeof(int))field.SetValue(wide,int.MinValue);
   else if(field.FieldType==typeof(uint))field.SetValue(wide,uint.MaxValue);
   else if(field.FieldType==typeof(ulong))field.SetValue(wide,ulong.MaxValue);
   else if(field.FieldType==typeof(string)){
    string name=field.Name;
    if(name=="RawProcessSlot"||name=="RawThreadSlot")field.SetValue(wide,long.MinValue.ToString(System.Globalization.CultureInfo.InvariantCulture));
    else if(name=="RootCreated"||name=="RootExited"||name=="AuthoritativeEpochQpc"||name=="QpcFrequency")field.SetValue(wide,new string('9',20));
   }
  }
  wide.CreateReturned=wide.ResumeIssued=wide.OriginalTerminal=wide.PreloadCompleted=wide.SourceLeaseClosesReturned=true;
  wide.ReceiptReadback=wide.ReceiptCloseReturned=true;wide.PreloadRecheckedAfterTerminal=false;wide.YActive=0;
  wide.Exit=uint.MaxValue;wide.IssueCode="BINDING_COMPONENT_EXPECTED_TWO_ZERO";
  var appended=new List<A.Call>();
  for(int i=failedCount;i<failed.NativeCalls.Length;i++){
   var row=failed.NativeCalls[i];
   appended.Add(new A.Call{Api=row.Api,Tail=false,Read=row.Read,Write=row.Write,Returned=row.Api=="CreateFileW"?ulong.MaxValue:row.Api=="LocalFree_descriptor"?0UL:1UL,Error=int.MinValue});
  }
  var write=appended.Find(x=>x.Api=="WriteFile_authority_record");
  int insert=appended.FindIndex(x=>x.Api=="FlushFileBuffers_authority_record");
  appended.Insert(insert,new A.Call{Api=write.Api,Tail=false,Read=0,Write=8192,Returned=1,Error=int.MinValue});
  appended.Insert(insert,new A.Call{Api=write.Api,Tail=false,Read=0,Write=8192,Returned=1,Error=int.MinValue});
  foreach(var row in appended){if(row.Api=="ReadFile_authority_record")row.Read=65537;if(row.Api=="WriteFile_authority_record")row.Write=8192;}
  Need(appended.Count==22,"EXACT_64K_SEAL_SUFFIX_ROWS");
  int prefixCount=420;wide.NativeCalls=new A.Call[prefixCount+22];
  for(int i=0;i<prefixCount;i++)wide.NativeCalls[i]=new A.Call{Api="UNCHANGED_PREFIX_ONLY"};
  appended.CopyTo(wide.NativeCalls,prefixCount);
  Reply("complete_nonzero_22_call_typed_box",wide,prefixCount,FailedPrefix,true,8192);
  wide.Issue=new string('\uffff',256);
  Reply("seal_exception_type_256_UTF16_upper",wide,prefixCount,FailedPrefix,true,8192);
  Load(wide,prefixCount,FailedPrefix);string bounded=A.ReadFinalPacketJson();Console.WriteLine("{\"typed_late_suffix_bytes\":"+bounded.Length+",\"cap\":8192}");
  wide.IssueCode=new string('\uffff',20000);Reply("oversize_suffix_retains_UNKNOWN",wide,prefixCount,FailedPrefix,false,16384);
  var unavailable=Read(FailedPath,"ec0f74cae3585ba1f21b2017c38a6c6750122de9a522126ac96ebf794c25a7c9");unavailable.ReceiptReadback=false;Load(unavailable,failedCount,FailedPrefix);
  string unknown=A.ReadFinalPacketJson();var unknownPacket=Obj(Json.DeserializeObject(unknown));
  Row("missing_prefix_retained_without_retry",(string)unknownPacket["state"]=="UNKNOWN_PREFIX_UNAVAILABLE"&&(bool)unknownPacket["full_state_retained_in_authority"]&&Arr(unknownPacket["appended_calls"]).Length==0&&unknown.Length<=8192,unknown.Length);
  // Exercise only Begin's pure bookkeeping. No native delegate is ever invoked.
  var calls=(IList)AT.GetField("Calls",Private).GetValue(null);Set("Epoch",Stopwatch.GetTimestamp());Set("Tail",false);
  for(int i=0;i<334;i++)calls.Add(new A.Call{Api="SYNTHETIC_EXISTING_RESERVATION",Tail=false});
  int reserved=(int)AT.GetMethod("Begin",Private).Invoke(null,new object[]{"MEMORY_ONLY_RESERVATION",0,0});BookkeepingReservations++;
  Row("work_334_admits_last_slot",reserved==334&&calls.Count==335,0);
  ExpectedBeginRefusal("work_335_rejects_next",335,calls);calls.Clear();
  Set("Tail",true);for(int i=0;i<255;i++)calls.Add(new A.Call{Api="SYNTHETIC_EXISTING_RESERVATION",Tail=true});
  reserved=(int)AT.GetMethod("Begin",Private).Invoke(null,new object[]{"MEMORY_ONLY_RESERVATION",0,0});BookkeepingReservations++;
  Row("tail_255_admits_last_slot",reserved==255&&calls.Count==256,0);
  ExpectedBeginRefusal("tail_256_rejects_next",256,calls);calls.Clear();
  Need(handles.Count==0&&calls.Count==0,"MEMORY_STATE_DRAINED");
  Console.WriteLine("{\"cases_pass\":"+Cases+",\"synthetic_bookkeeping_reservations\":"+BookkeepingReservations+",\"project_native_invocations\":0,\"Root_S_P_starts\":0,\"Job_creates\":0,\"formal_Native_starts\":0}");return 0;
 }
}
