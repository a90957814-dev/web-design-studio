# Opens the preview as one app window, then restores it and puts it on the right half of the screen.
# Chrome may ignore --window-position, or open minimized, when it is already running.
Add-Type -A System.Windows.Forms
Add-Type -TypeDefinition 'using System;using System.Text;using System.Collections.Generic;using System.Runtime.InteropServices;
public class DS{delegate bool P(IntPtr h,IntPtr l);
[DllImport("user32.dll")]static extern bool EnumWindows(P p,IntPtr l);
[DllImport("user32.dll")]static extern bool IsWindowVisible(IntPtr h);
[DllImport("user32.dll",CharSet=CharSet.Unicode)]static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
[DllImport("user32.dll")]static extern bool ShowWindow(IntPtr h,int c);
[DllImport("user32.dll")]static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int t,uint f);
public static List<IntPtr> Find(string t){var r=new List<IntPtr>();EnumWindows((h,l)=>{var s=new StringBuilder(300);GetWindowText(h,s,300);if(IsWindowVisible(h)&&s.ToString().Contains(t))r.Add(h);return true;},IntPtr.Zero);return r;}
public static void Place(IntPtr h,int x,int y,int w,int t){ShowWindow(h,9);SetWindowPos(h,IntPtr.Zero,x,y,w,t,0x40);SetForegroundWindow(h);}}'
$a = [Windows.Forms.Screen]::PrimaryScreen.WorkingArea
$w = [int][Math]::Floor($a.Width / 2)
$before = [DS]::Find($env:DS_TITLE)
Start-Process -FilePath $env:DS_BIN -ArgumentList "--app=$env:DS_URL", "--window-position=$($a.X + $w),$($a.Y)", "--window-size=$w,$($a.Height)"
foreach ($i in 1..40) {
  Start-Sleep -Milliseconds 200
  $new = @([DS]::Find($env:DS_TITLE) | Where-Object { $before -notcontains $_ })
  if ($new.Count) { [DS]::Place($new[0], $a.X + $w, $a.Y, $w, $a.Height); break }
}
