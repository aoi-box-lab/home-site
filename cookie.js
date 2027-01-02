// 訪問者番号を固定入口側に覚える
const vid = localStorage.getItem("vid");
if (vid) document.currentScript.dataset.vid = vid;
