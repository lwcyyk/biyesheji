using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;

public static class G2PublicationInteropV575
{
    [StructLayout(LayoutKind.Sequential)]
    public struct FileTime { public uint Low, High; public ulong Value { get { return ((ulong)High << 32) | Low; } } }
    [DllImport("kernel32.dll", SetLastError=true)] public static extern uint GetProcessId(IntPtr process);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern uint WaitForSingleObject(IntPtr process,uint milliseconds);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool CloseHandle(IntPtr handle);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GetProcessTimes(IntPtr process,out FileTime born,out FileTime exited,out FileTime kernel,out FileTime user);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GetExitCodeProcess(IntPtr process,out uint code);
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] private static extern bool QueryFullProcessImageName(IntPtr process,uint flags,StringBuilder image,ref uint chars);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool IsProcessInJob(IntPtr process,IntPtr job,out bool inJob);

    // Transfer the exact creation handle away from automatic framework close.
    // The caller keeps the raw value until one explicit CloseHandle returns.
    public static IntPtr Take(SafeHandle handle)
    {
        bool added=false;
        try {
            handle.DangerousAddRef(ref added);
            if(handle.IsInvalid || handle.IsClosed) throw new InvalidOperationException("HANDLE_TRANSFER_STATE");
            IntPtr value=handle.DangerousGetHandle();
            handle.SetHandleAsInvalid();
            return value;
        } finally { if(added)handle.DangerousRelease(); }
    }
    public static string Image(IntPtr process)
    {
        uint chars=2048;StringBuilder image=new StringBuilder((int)chars);
        if(!QueryFullProcessImageName(process,0,image,ref chars) || chars==0 || chars>=2048)
            throw new Win32Exception(Marshal.GetLastWin32Error());
        return image.ToString();
    }
}
