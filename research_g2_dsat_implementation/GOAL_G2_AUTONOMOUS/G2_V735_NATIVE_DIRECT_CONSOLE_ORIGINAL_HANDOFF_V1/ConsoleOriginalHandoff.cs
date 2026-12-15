using System;
using System.ComponentModel;
using System.Runtime.InteropServices;

public static class G2ConsoleOriginalHandoffV735
{
    private const uint QueryAndSynchronize = 0x00101000;
    private const uint WaitTimeout = 258;

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint GetProcessId(IntPtr process);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetProcessTimes(IntPtr process, out ulong created, out ulong exited,
                                               out ulong kernel, out ulong user);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint WaitForSingleObject(IntPtr process, uint milliseconds);

    [DllImport("kernel32.dll")]
    private static extern IntPtr GetCurrentProcess();

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool DuplicateHandle(IntPtr sourceProcess, IntPtr sourceObject,
                                               IntPtr destinationProcess, out IntPtr destinationObject,
                                               uint access, bool inheritable, uint options);

    private static void VerifyLive(IntPtr original, uint expectedPid, ulong expectedCreated)
    {
        uint pid = GetProcessId(original);
        if (pid == 0) throw new Win32Exception(Marshal.GetLastWin32Error());
        ulong created, exited, kernel, user;
        if (!GetProcessTimes(original, out created, out exited, out kernel, out user))
            throw new Win32Exception(Marshal.GetLastWin32Error());
        uint wait = WaitForSingleObject(original, 0);
        if (wait == UInt32.MaxValue) throw new Win32Exception(Marshal.GetLastWin32Error());
        if (pid != expectedPid || created != expectedCreated || exited != 0 || wait != WaitTimeout)
            throw new InvalidOperationException("ORIGINAL_HANDOFF_LIVE_BIRTH");
    }

    // Returns a value in the destination's handle table. The destination owns it.
    // Both creation handles are borrowed and stay owned by the console.
    public static ulong OfferQueryWait(SafeHandle original, uint originalPid, ulong originalCreated,
                                       SafeHandle destination, uint destinationPid, ulong destinationCreated)
    {
        if (original == null || destination == null || originalPid == destinationPid ||
            originalPid == 0 || destinationPid == 0 || originalCreated == 0 || destinationCreated == 0)
            throw new ArgumentException("ORIGINAL_HANDOFF_SCOPE");
        bool originalRef = false;
        bool destinationRef = false;
        try
        {
            original.DangerousAddRef(ref originalRef);
            destination.DangerousAddRef(ref destinationRef);
            if (original.IsInvalid || destination.IsInvalid)
                throw new InvalidOperationException("ORIGINAL_HANDOFF_HANDLE");
            IntPtr subject = original.DangerousGetHandle();
            IntPtr receiver = destination.DangerousGetHandle();
            VerifyLive(subject, originalPid, originalCreated);
            VerifyLive(receiver, destinationPid, destinationCreated);
            IntPtr remote;
            if (!DuplicateHandle(GetCurrentProcess(), subject, receiver, out remote, QueryAndSynchronize, false, 0))
                throw new Win32Exception(Marshal.GetLastWin32Error());
            return unchecked((ulong)remote.ToInt64());
        }
        finally
        {
            if (destinationRef) destination.DangerousRelease();
            if (originalRef) original.DangerousRelease();
        }
    }
}
