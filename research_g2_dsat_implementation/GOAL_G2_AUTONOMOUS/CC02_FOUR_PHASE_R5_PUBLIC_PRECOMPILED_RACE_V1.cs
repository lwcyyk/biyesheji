
using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;

namespace CC02PublicRace
{
    public sealed class Attempt
    {
        [DllImport("kernel32.dll", EntryPoint="CreateFileW", ExactSpelling=true,
            SetLastError=true, CharSet=CharSet.Unicode, CallingConvention=CallingConvention.Winapi)]
        static extern IntPtr CreateFile(string path,uint access,uint sharing,IntPtr attributes,
            uint create,uint flags,IntPtr template);

        public sealed class Result
        {
            public bool Issued {get; internal set;}
            public IntPtr Original {get; internal set;}
            public int Error {get; internal set;}
            internal Result(){Original=new IntPtr(-1);Error=-1;}
        }

        readonly Result[] results={new Result(),new Result()};
        readonly Thread[] workers=new Thread[2];
        readonly Barrier gate=new Barrier(2);
        int started;
        public bool Drained {get;private set;}
        public bool InWindow {get;private set;}
        public Result First {get{return results[0];}}
        public Result Second {get{return results[1];}}

        static int Millis(long deadline){
            long remaining=deadline-Stopwatch.GetTimestamp();
            return (int)Math.Min(10000,Math.Max(0,remaining*1000.0/Stopwatch.Frequency));
        }

        void Submit(string target,long deadline,Result result)
        {
            int wait=Millis(deadline);
            if(wait==0||!gate.SignalAndWait(wait)||Stopwatch.GetTimestamp()>=deadline)return;
            result.Issued=true;
            IntPtr original=CreateFile(target,0x40020080,0,IntPtr.Zero,1,0x00200000,IntPtr.Zero);
            int error=Marshal.GetLastWin32Error();
            result.Original=original;
            result.Error=original==new IntPtr(-1)?error:0;
        }

        public void Once(string target,long deadline)
        {
            if(Interlocked.CompareExchange(ref started,1,0)!=0)
                throw new InvalidOperationException("PUBLIC_RACE_ALREADY_STARTED");
            if(string.IsNullOrEmpty(target)||!System.IO.Path.IsPathRooted(target))
                throw new ArgumentException("PUBLIC_RACE_TARGET");
            if(Millis(deadline)==0){gate.Dispose();Drained=true;return;}
            for(int i=0;i<workers.Length;i++){
                Result slot=results[i];
                workers[i]=new Thread(delegate(){Submit(target,deadline,slot);}) {IsBackground=true};
                workers[i].Start();
            }
            foreach(Thread worker in workers){
                if(!worker.Join(Millis(deadline)))return;
            }
            Drained=true;
            InWindow=Stopwatch.GetTimestamp()<deadline;
            gate.Dispose();
        }
    }
}
