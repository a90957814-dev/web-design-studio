// 맥에서 시안을 새 창으로 열고 화면 오른쪽 절반에 놓는다. osascript -l JavaScript window.js <주소>
// 기본 브라우저가 사파리나 크롬 계열이 아니거나 제어를 허락받지 못하면 실패로 끝나고, preview.mjs가 평소처럼 연다.
ObjC.import("AppKit");
function run([url]) {
  const at = $.NSWorkspace.sharedWorkspace.URLForApplicationToOpenURL($.NSURL.URLWithString(url));
  const id = ObjC.unwrap($.NSBundle.bundleWithURL(at).bundleIdentifier);
  const safari = id === "com.apple.Safari";
  if (!safari && !["com.google.Chrome", "com.microsoft.edgemac", "com.brave.Browser"].includes(id)) throw new Error("모르는 브라우저: " + id);
  const app = Application(id);
  let win;
  if (safari) {
    app.Document({ url }).make();
    win = app.windows[0];
  } else {
    win = app.Window().make();
    win.activeTab.url = url;
  }
  // 여기서부터 실패하면 창은 이미 떠 있으니 다시 열지 않는다.
  try {
    const s = $.NSScreen.screens.objectAtIndex(0), f = s.frame, v = s.visibleFrame, w = Math.floor(v.size.width / 2);
    // 맥은 화면 아래에서부터 재고, 창 위치는 위에서부터 잰다.
    win.bounds = { x: v.origin.x + v.size.width - w, y: f.size.height - v.origin.y - v.size.height, width: w, height: v.size.height };
    app.activate();
  } catch (e) { console.log("창 자리를 옮기지 못했어요: " + e); }
}
