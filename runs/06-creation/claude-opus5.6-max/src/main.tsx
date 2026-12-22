import '@fontsource-variable/noto-serif-sc/wght.css';
import 'lxgw-wenkai-webfont/lxgwwenkai-regular.css';
import './ui/styles.css';
import { render } from 'preact';
import { App } from './ui/app.tsx';

render(<App />, document.getElementById('app')!);

if ('serviceWorker' in navigator) {
  if (import.meta.env.PROD) {
    addEventListener('load', () => void navigator.serviceWorker.register('./sw.js').catch(() => {}));
  } else {
    // 开发时不要被之前装好的离线版本挡住
    void navigator.serviceWorker.getRegistrations().then((rs) => rs.forEach((r) => void r.unregister()));
  }
}
