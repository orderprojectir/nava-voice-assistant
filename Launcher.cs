using System;
using System.IO;
using System.Runtime.InteropServices;

class Nava {
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
    static extern bool SetDllDirectory(string path);

    [DllImport("python310.dll", CallingConvention=CallingConvention.Cdecl)]
    static extern int Py_Main(int argc, IntPtr argv);

    static int Main(string[] args) {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        string runtime = Path.Combine(root, "runtime");
        Directory.SetCurrentDirectory(root);
        if (!File.Exists(Path.Combine(runtime,"python310.dll")) ||
            !File.Exists(Path.Combine(root,"app.py")) || !SetDllDirectory(runtime)) {
            Console.Error.WriteLine("Keep Nava.exe in the Nava folder with runtime and app.py.");
            Console.ReadLine();
            return 1;
        }
        bool setup = args.Length == 1 && args[0] == "--install-ai";
        string[] cmd = {Path.Combine(root,"Nava.exe"), "-I", "-B", "-X", "utf8", Path.Combine(root,setup ? "download.py" : "app.py"),
                        args.Length == 1 && args[0] == "--no-browser" ? "--no-browser" : "--desktop"};
        IntPtr argv = Marshal.AllocHGlobal((cmd.Length+1)*IntPtr.Size);
        for(int i=0;i<cmd.Length;i++)
            Marshal.WriteIntPtr(argv, i*IntPtr.Size, Marshal.StringToHGlobalUni(cmd[i]));
        Marshal.WriteIntPtr(argv, cmd.Length*IntPtr.Size, IntPtr.Zero);
        try { return Py_Main(cmd.Length,argv); }
        finally {
            for(int i=0;i<cmd.Length;i++) Marshal.FreeHGlobal(Marshal.ReadIntPtr(argv,i*IntPtr.Size));
            Marshal.FreeHGlobal(argv);
        }
    }
}
