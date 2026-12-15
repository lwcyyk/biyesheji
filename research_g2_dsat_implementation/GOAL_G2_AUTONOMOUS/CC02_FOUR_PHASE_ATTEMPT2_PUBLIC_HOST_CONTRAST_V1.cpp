
#include <windows.h>
#include <bcrypt.h>
#include <cstdio>
#include <string>
#include <string_view>
#include <climits>

static const wchar_t Root[] =
L"C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell";

typedef int (WINAPI *initialize_fn)(const char*,const char*,int,const char**,const char**,void**,unsigned*);
typedef int (WINAPI *execute_fn)(void*,unsigned,int,const char**,const char*,unsigned*);
typedef int (WINAPI *shutdown_fn)(void*,unsigned);

static std::string utf8(const std::wstring& s)
{
    int n=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,s.data(),static_cast<int>(s.size()),nullptr,0,nullptr,nullptr);
    if(n<=0)return {};
    std::string out(n,'\0');
    if(WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,s.data(),static_cast<int>(s.size()),out.data(),n,nullptr,nullptr)!=n)return {};
    return out;
}


static constexpr char EmbeddedTpa[] =
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.DataContractSerialization.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\pwsh.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Linq.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.EventLog.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.VisualBasic.Core.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.CoreCLR.Eventing.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.CSharp.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.Web.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Win32.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.DirectoryServices.AccountManagement.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Buffers.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Formats.Asn1.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.FileSystem.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Compression.FileSystem.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.Debug.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Text.Json.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.Contracts.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Win32.Registry.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.Aero.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Compression.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.AppContext.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Collections.Specialized.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Collections.Concurrent.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.Serialization.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.MemoryMappedFiles.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Collections.Immutable.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Collections.NonGeneric.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Globalization.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Text.Encodings.Web.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Collections.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.Annotations.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.DataAnnotations.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.StackTrace.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.EventBasedAsync.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Tasks.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.TypeConverter.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.OpenSsl.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.FileVersionInfo.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Forms.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Configuration.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Linq.Parallel.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Presentation.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Security.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Console.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Core.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.UnmanagedMemoryStream.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Data.Common.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationCore.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.FileSystem.AccessControl.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Data.DataSetExtensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.DiagnosticSource.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.NameResolution.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Data.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Memory.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.Process.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.DirectoryServices.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Pipes.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Dynamic.Runtime.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.TextWriterTraceListener.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.Tools.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.TraceSource.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Compression.Brotli.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.Tracing.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Transactions.Local.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Numerics.Vectors.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Drawing.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework-SystemDrawing.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Globalization.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.Windows.Core.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Formats.Tar.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Globalization.Calendars.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Compression.ZipFile.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.FileSystem.DriveInfo.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Http.Json.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.FileSystem.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\microsoft.management.infrastructure.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.FileSystem.Watcher.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Drawing.Design.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Linq.AsyncEnumerable.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.NetTcp.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.IsolatedStorage.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Pipelines.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Pipes.AccessControl.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Linq.Expressions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Linq.Queryable.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.Composition.Registration.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Http.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.WebSockets.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.HttpListener.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Mail.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.NetworkInformation.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Ping.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ValueTuple.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Quic.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Requests.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.ServerSentEvents.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.ServicePoint.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Sockets.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.WebClient.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.WebHeaderCollection.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.WebProxy.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.WebSockets.Client.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Numerics.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ObjectModel.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.CoreLib.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.Uri.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.Xml.Linq.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.Xml.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.DispatchProxy.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.XmlDocument.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Emit.ILGeneration.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Text.Encoding.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Emit.Lightweight.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Emit.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Metadata.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.CodeDom.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.TypeExtensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Resources.Reader.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.NetFramingBase.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Resources.ResourceManager.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xaml.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Resources.Writer.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.CompilerServices.Unsafe.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Management.Infrastructure.CimCmdlets.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Web.HttpUtility.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.CompilerServices.VisualC.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Handles.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.InteropServices.JavaScript.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.InteropServices.RuntimeInformation.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.InteropServices.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Intrinsics.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Loader.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.XPath.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Numerics.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Serialization.Formatters.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Serialization.Json.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Serialization.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Serialization.Xml.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Serialization.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.Commands.Utility.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.AccessControl.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Claims.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Algorithms.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Cng.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Csp.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Encoding.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.X509Certificates.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Principal.Windows.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Principal.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.SecureString.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceProcess.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Text.Encoding.CodePages.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Forms.Design.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Text.Encoding.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Text.RegularExpressions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.AccessControl.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Channels.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework-SystemCore.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Overlapped.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Tasks.Dataflow.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Tasks.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Tasks.Parallel.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Thread.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.ThreadPool.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.Timer.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Threading.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\WindowsFormsIntegration.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Transactions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Web.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.Linq.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.ReaderWriter.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.XDocument.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.XPath.XDocument.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.XmlSerializer.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Xml.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\mscorlib.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\netstandard.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Accessibility.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\DirectWriteForwarder.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.VisualBasic.Forms.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.VisualBasic.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Win32.Registry.AccessControl.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Win32.SystemEvents.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework-SystemData.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework-SystemXml.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework-SystemXmlLinq.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.Aero2.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.AeroLite.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.Classic.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.Fluent.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.Luna.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationFramework.Royale.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\PresentationUI.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\ReachFramework.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Configuration.ConfigurationManager.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Design.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.EventLog.Messages.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Diagnostics.PerformanceCounter.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Drawing.Common.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Drawing.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Formats.Nrbf.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Packaging.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Printing.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.Windows.GdiPlus.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Resources.Extensions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.CodeAnalysis.CSharp.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Pkcs.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Management.Automation.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.ProtectedData.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Cryptography.Xml.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Security.Permissions.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Controls.Ribbon.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Forms.Design.Editors.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Forms.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.WSMan.Runtime.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Input.Manipulations.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Windows.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\WindowsBase.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\UIAutomationClient.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\UIAutomationClientSideProviders.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\UIAutomationProvider.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\UIAutomationTypes.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Humanizer.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.Security.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Json.More.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\JsonPointer.Net.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\JsonSchema.Net.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Markdig.Signed.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.ApplicationInsights.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.WSMan.Management.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Bcl.AsyncInterfaces.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Data.OleDb.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.CodeAnalysis.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.Extensions.ObjectPool.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\microsoft.management.infrastructure.native.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Management.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.MarkdownRender.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ComponentModel.Composition.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\getfilesiginforedistwrapper.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Newtonsoft.Json.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Data.Odbc.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Data.SqlClient.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.DirectoryServices.Protocols.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.SDK.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.Security.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.IO.Ports.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Net.Http.WinHttpHandler.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Reflection.Context.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Runtime.Caching.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.Http.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.Duplex.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.Primitives.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceModel.Syndication.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.ServiceProcess.ServiceController.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Speech.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Web.Services.Description.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.Commands.Diagnostics.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.Commands.Management.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.ConsoleHost.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\Microsoft.PowerShell.GraphicalHost.dll;"
    "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\System.Private.CoreLib.dll";
static_assert(sizeof(EmbeddedTpa)==46126,"Exact embedded original TPA bytes");
static const wchar_t Managed[]=L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_FOUR_PHASE_ATTEMPT2_PUBLIC_HOST_CONTRAST_V1.dll";

static long long WorkUntil=0,TailUntil=0;
static bool before(long long until)
{
    LARGE_INTEGER now{};
    return until>0&&QueryPerformanceCounter(&now)&&now.QuadPart<until;
}
static bool decimal_field(const std::string& json,const char* name,long long& value)
{
    std::string key=std::string("\"")+name+"\":\"";
    size_t at=json.find(key);
    if(at==std::string::npos||json.find(key,at+key.size())!=std::string::npos)return false;
    at+=key.size();
    if(at>=json.size()||json[at]<'1'||json[at]>'9')return false;
    long long result=0;unsigned digits=0;
    while(at<json.size()&&json[at]>='0'&&json[at]<='9'){
        unsigned next=static_cast<unsigned>(json[at++]-'0');
        if(++digits>19||result>(LLONG_MAX-next)/10)return false;
        result=result*10+next;
    }
    if(at>=json.size()||json[at]!='"')return false;
    value=result;return true;
}
__attribute__((noinline))
static bool bind_clock(const std::string& encoded)
{
    if(encoded.empty()||encoded.size()>4096||encoded.size()%4)return false;
    std::string json;json.reserve(encoded.size()/4*3);
    unsigned accumulator=0,bits=0,padding=0;
    for(char ch:encoded){
        if(ch=='='){padding++;if(padding>2) return false;continue;}
        if(padding)return false;
        int digit=ch>='A'&&ch<='Z'?ch-'A':ch>='a'&&ch<='z'?ch-'a'+26:
            ch>='0'&&ch<='9'?ch-'0'+52:ch=='+'?62:ch=='/'?63:-1;
        if(digit<0)return false;
        accumulator=(accumulator<<6)|static_cast<unsigned>(digit);bits+=6;
        if(bits>=8){bits-=8;json.push_back(static_cast<char>((accumulator>>bits)&255));}
    }
    if((padding==0&&bits!=0)||(padding==1&&bits!=2)||(padding==2&&bits!=4)||
        (bits&&(accumulator&((1u<<bits)-1u))))return false;
    long long work=0,tail=0;
    if(!decimal_field(json,"workDeadline",work)||!decimal_field(json,"tailDeadline",tail))return false;
    LARGE_INTEGER frequency{},now{};
    if(!QueryPerformanceFrequency(&frequency)||!QueryPerformanceCounter(&now)||frequency.QuadPart<=0||
        frequency.QuadPart>LLONG_MAX/150||now.QuadPart<=0||work<=now.QuadPart||tail<=work||
        work-now.QuadPart>120*frequency.QuadPart||tail-work>30*frequency.QuadPart)return false;
    WorkUntil=work;TailUntil=tail;return true;
}

struct ReadLease
{
    HANDLE handle=INVALID_HANDLE_VALUE;
    // Non-inherited source capability is reclaimed by the original process terminal.
    ~ReadLease()=default;
    ReadLease()=default;
    ReadLease(const ReadLease&)=delete;
    ReadLease& operator=(const ReadLease&)=delete;
};

static bool pinned_bytes(const wchar_t* path,DWORD width,const char* expected,ReadLease& lease,std::string& body)
{
    if(!before(WorkUntil))return false;
    lease.handle=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT,nullptr);
    if(lease.handle==INVALID_HANDLE_VALUE)return false;
    FILE_ATTRIBUTE_TAG_INFO attrs{};
    if(!before(WorkUntil)||!GetFileInformationByHandleEx(lease.handle,FileAttributeTagInfo,&attrs,sizeof attrs)||
        (attrs.FileAttributes&(FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_DIRECTORY))!=0)return false;
    const std::wstring final=std::wstring(L"\\\\?\\")+path;
    std::wstring read(final.size()+1,L'\0');
    if(!before(WorkUntil))return false;
    DWORD length=GetFinalPathNameByHandleW(lease.handle,read.data(),static_cast<DWORD>(read.size()),0);
    if(length!=final.size()||read.compare(0,length,final)!=0)return false;

    if(width==MAXDWORD)return false;
    body.resize(static_cast<size_t>(width)+1);
    DWORD got=0;
    if(!before(WorkUntil)||!ReadFile(lease.handle,body.data(),width+1,&got,nullptr)||got!=width)return false;
    body.resize(width);
    // The constant is the Windows SDK BCRYPT_SHA256_ALG_HANDLE value.
    const auto sha256=reinterpret_cast<BCRYPT_ALG_HANDLE>(static_cast<ULONG_PTR>(0x00000041));
    UCHAR sha[32];
    if(!before(WorkUntil)||BCryptHash(sha256,nullptr,0,reinterpret_cast<PUCHAR>(body.data()),width,sha,sizeof sha)!=0)return false;
    static const char hex[]="0123456789abcdef";
    char digest[65]{};
    for(unsigned i=0;i<sizeof sha;i++){digest[2*i]=hex[sha[i]>>4];digest[2*i+1]=hex[sha[i]&15];}
    return std::string(digest)==expected;
}

static bool local_manifest(std::string_view list,const std::string& root)
{
    std::string prefix=root+"\\";
    size_t start=0;
    unsigned count=0;
    while(start<list.size()){
        size_t end=list.find(';',start);
        std::string_view item=list.substr(start,(end==std::string::npos?list.size():end)-start);
        if(item.compare(0,prefix.size(),prefix)!=0||item.size()<=prefix.size())return false;
        const std::string_view leaf=item.substr(prefix.size());
        if(leaf.find_first_of("\\/:")!=std::string::npos||leaf.find("..")!=std::string::npos||
            leaf.size()<4||leaf.compare(leaf.size()-4,4,".dll")!=0)return false;
        count++;
        if(end==std::string::npos)break;
        start=end+1;
    }
    return count==279;
}

__attribute__((noinline))
static std::string current_image()
{
    wchar_t self[32768];
    if(!before(WorkUntil))return {};
    DWORD count=GetModuleFileNameW(nullptr,self,32768);
    if(!count||count>=32768)return {};
    return utf8(std::wstring(self,count));
}

int wmain(int argc,wchar_t** argv)
{
    if(argc!=2)return 2;
    std::string ticket=utf8(argv[1]);
    if(!bind_clock(ticket))return 7;
    std::string root=utf8(Root);
    ReadLease managed;
    if(!local_manifest(std::string_view(EmbeddedTpa,sizeof(EmbeddedTpa)-1),root))return 3;
    {
        std::string managedBytes;
        if(!pinned_bytes(Managed,9728,"6ff859a4efee699aee4acfe17b0baf54189d1450d309fd70da47f31cf1a27114",managed,managedBytes))return 10;
    }
    if(!before(WorkUntil)||!SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32|LOAD_LIBRARY_SEARCH_USER_DIRS))return 4;
    if(!before(WorkUntil))return 4;
    auto cookie=AddDllDirectory(Root);
    if(!cookie)return 4;
    std::wstring image=std::wstring(Root)+L"\\coreclr.dll";
    if(!before(WorkUntil))return 5;
    auto module=LoadLibraryExW(image.c_str(),nullptr,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|
        LOAD_LIBRARY_SEARCH_SYSTEM32|LOAD_LIBRARY_SEARCH_USER_DIRS);
    if(!module)return 5;
    if(!before(WorkUntil))return 6;
    auto start=reinterpret_cast<initialize_fn>(GetProcAddress(module,"coreclr_initialize"));
    if(!before(WorkUntil))return 6;
    auto execute=reinterpret_cast<execute_fn>(GetProcAddress(module,"coreclr_execute_assembly"));
    if(!before(WorkUntil))return 6;
    auto shutdown=reinterpret_cast<shutdown_fn>(GetProcAddress(module,"coreclr_shutdown"));
    if(!start||!execute||!shutdown)return 6;
    std::string selfPath=current_image(),assembly=utf8(Managed);
    if(selfPath.empty()||assembly.empty())return 7;
    const char* keys[]={"TRUSTED_PLATFORM_ASSEMBLIES","APP_PATHS","NATIVE_DLL_SEARCH_DIRECTORIES"};
    const char* values[]={EmbeddedTpa,root.c_str(),root.c_str()};
    void* instance=nullptr;
    unsigned domain=0;
    if(!before(WorkUntil))return 8;
    int hr=start(selfPath.c_str(),"CC02PublicRunnerResidency",3,keys,values,&instance,&domain);
    if(hr<0){if(before(TailUntil))std::fprintf(stderr,"CoreCLR init 0x%08x\n",(unsigned)hr);return 8;}
    unsigned managedExit=99;
    if(!before(WorkUntil))return 9;
    const char* forwarded[]={ticket.c_str()}; hr=execute(instance,domain,1,forwarded,assembly.c_str(),&managedExit);
    if(!before(TailUntil))return 2;
    int term=shutdown(instance,domain);
    if(hr<0||term<0){if(before(TailUntil))std::fprintf(stderr,"CoreCLR execute/shutdown 0x%08x/0x%08x\n",(unsigned)hr,(unsigned)term);return 9;}
    return static_cast<int>(managedExit);
}
