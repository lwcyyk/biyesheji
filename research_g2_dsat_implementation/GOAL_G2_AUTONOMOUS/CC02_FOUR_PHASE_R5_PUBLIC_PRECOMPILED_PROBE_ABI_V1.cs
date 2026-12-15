using System.Runtime.InteropServices;
public static class CC02SyntheticNative {
    [DllImport("advapi32.dll",EntryPoint="AccessCheck",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 AccessCheck(System.Byte[] p0, System.IntPtr p1, System.UInt32 p2, System.Byte[] p3, [Out] System.Byte[] p4, ref System.Int32 p5, ref System.Int32 p6, ref System.Int32 p7);
    [DllImport("kernel32.dll",EntryPoint="CloseHandle",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 CloseHandle(System.IntPtr p0);
    [DllImport("kernel32.dll",EntryPoint="CreateFileW",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.IntPtr CreateFileW(System.String p0, System.UInt32 p1, System.UInt32 p2, System.IntPtr p3, System.UInt32 p4, System.UInt32 p5, System.IntPtr p6);
    [DllImport("advapi32.dll",EntryPoint="DuplicateToken",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 DuplicateToken(System.IntPtr p0, System.Int32 p1, ref System.IntPtr p2);
    [DllImport("kernel32.dll",EntryPoint="FlushFileBuffers",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 FlushFileBuffers(System.IntPtr p0);
    [DllImport("kernel32.dll",EntryPoint="GetCurrentProcess",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.IntPtr GetCurrentProcess();
    [DllImport("kernel32.dll",EntryPoint="GetFileInformationByHandleEx",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 GetFileInformationByHandleEx(System.IntPtr p0, System.Int32 p1, [Out] System.Byte[] p2, System.UInt32 p3);
    [DllImport("kernel32.dll",EntryPoint="GetFinalPathNameByHandleW",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.UInt32 GetFinalPathNameByHandleW(System.IntPtr p0, [Out] System.Text.StringBuilder p1, System.UInt32 p2, System.UInt32 p3);
    [DllImport("advapi32.dll",EntryPoint="GetKernelObjectSecurity",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 GetKernelObjectSecurity(System.IntPtr p0, System.UInt32 p1, [Out] System.Byte[] p2, System.UInt32 p3, ref System.Int32 p4);
    [DllImport("kernel32.dll",EntryPoint="GetNamedPipeServerProcessId",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 GetNamedPipeServerProcessId(Microsoft.Win32.SafeHandles.SafePipeHandle p0, ref System.UInt32 p1);
    [DllImport("kernel32.dll",EntryPoint="GetProcessTimes",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 GetProcessTimes(System.IntPtr p0, ref System.Int64 p1, ref System.Int64 p2, ref System.Int64 p3, ref System.Int64 p4);
    [DllImport("kernel32.dll",EntryPoint="GetStdHandle",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.IntPtr GetStdHandle(System.Int32 p0);
    [DllImport("kernel32.dll",EntryPoint="MoveFileExW",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 MoveFileExW(System.String p0, System.String p1, System.UInt32 p2);
    [DllImport("ntdll.dll",EntryPoint="NtQueryInformationFile",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 NtQueryInformationFile(System.IntPtr p0, [Out] System.Int64[] p1, [Out] System.Byte[] p2, System.UInt32 p3, System.Int32 p4);
    [DllImport("kernel32.dll",EntryPoint="QueryFullProcessImageNameW",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 QueryFullProcessImageNameW(System.IntPtr p0, System.UInt32 p1, [Out] System.Text.StringBuilder p2, ref System.Int32 p3);
    [DllImport("kernel32.dll",EntryPoint="ReadFile",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 ReadFile(System.IntPtr p0, [Out] System.Byte[] p1, System.UInt32 p2, ref System.Int32 p3, System.IntPtr p4);
    [DllImport("kernel32.dll",EntryPoint="SetStdHandle",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 SetStdHandle(System.Int32 p0, System.IntPtr p1);
    [DllImport("kernel32.dll",EntryPoint="WriteFile",SetLastError=true,ExactSpelling=true,CharSet=CharSet.Unicode,CallingConvention=CallingConvention.Winapi)]
    public static extern System.Int32 WriteFile(System.IntPtr p0, System.Byte[] p1, System.UInt32 p2, ref System.Int32 p3, System.IntPtr p4);
}
