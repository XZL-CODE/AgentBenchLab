/** 今天：来找你的几只，手头的事，再装一只 */
import { useState } from 'preact/hooks';
import { dayOf, daysBetween, fromDay, sayAgo, sayAhead, sayDate, WEEK } from '../core/day.ts';
import { dueOf, whyToday } from '../core/schedule.ts';
import type { Bag } from '../core/types.ts';
import { away, bags, byId, choosing, DEMO, oneMore, openMatters, pickContext, settings, today, todays } from '../state.ts';
import { Badge, Link } from './bits.tsx';
import { Capture } from './capture.tsx';
import { MatterRow, Need } from './matters.tsx';
import { CueText } from './open.tsx';
import { Pouch } from './pouch.tsx';
import { go } from './router.ts';

const NUM = ['零', '一', '两', '三', '四', '五', '六', '七', '八', '九'];
const say = (n: number): string => NUM[n] ?? String(n);

export function TodayPage() {
  // 装进第一只以后先留在原地，让人看到"装好了"，不要突然换成另一个页面
  const [first, setFirst] = useState(() => !bags.value.length);
  if (first || !bags.value.length) return <Welcome onLeave={() => setFirst(false)} />;
  const t = choosing.value ? null : todays.value;
  const picks = (t?.picks ?? []).map((id) => byId.value.get(id)).filter((b): b is Bag => !!b);
  const done = new Set(t?.done ?? []);
  const left = picks.filter((b) => !done.has(b.id)).length;
  const d = fromDay(today.value);
  const live = bags.value.filter((b) => b.state === 'live');
  const more = live.some((b) => !picks.includes(b));
  // 下一次有东西来是哪天。今天刚拆过的也算，它们也排好了日子
  const queued = live.some((b) => !picks.includes(b) && dueOf(b, today.value) <= today.value);
  const next = live.reduce((a, b) => (dueOf(b, today.value) > today.value && (!a || dueOf(b, today.value) < a) ? dueOf(b, today.value) : a), '');
  const extra = () => {
    const b = oneMore();
    if (b) go(`/open/${b.id}`);
  };
  return (
    <main id="main" tabIndex={-1} class="home">
      <section class={`today ${picks.length ? '' : 'quiet'}`}>
        <div class="today-text">
          <p class="date">
            {d.getMonth() + 1} 月 {d.getDate()} 日，{WEEK[d.getDay()]}
          </p>
          <h1>
            {choosing.value ? (
              '正在挑今天的几只'
            ) : left ? (
              <>
                <span class="keep">今天有{say(left)}只</span>
                <span class="keep">来找你</span>
              </>
            ) : (
              <>
                <span class="keep">{picks.length ? '今天的' : '今天没有'}</span>
                <span class="keep">{picks.length ? '都看过了' : '要拆的'}</span>
              </>
            )}
          </h1>
          <p class="lead">
            {choosing.value
              ? '收藏多的时候要等一两秒。'
              : left
                ? '先看外面的签，想想里面写了什么，再拆。'
                : queued
                  ? '剩下的排着队，明天接着来。'
                  : next
                    ? `下一只${sayAhead(next, today.value)}来找你。`
                    : '再装几只，它们会自己排好日子。'}
          </p>
          {away.value >= 3 && left > 0 && (
            <p class="note">
              {away.value} 天没来了。不用补，还是一天最多{say(settings.value.daily)}只。
            </p>
          )}
          {!choosing.value && !left && more && (
            <button type="button" class="btn" onClick={extra}>
              {picks.length ? '再拆一只' : '现在就拆一只试试'}
            </button>
          )}
        </div>
        {picks.length > 0 && (
          <ul class="rack">
            {picks.map((b, i) => (
              <Hanging key={b.id} b={b} i={i} done={done.has(b.id)} />
            ))}
          </ul>
        )}
      </section>
      <section class="two">
        <div class="sheet">
          <h2>手头有什么事？</h2>
          <Need />
          {openMatters.value.length > 0 && (
            <div class="matter-list">
              {openMatters.value.slice(0, 3).map((m) => (
                <MatterRow m={m} key={m.id} />
              ))}
              {openMatters.value.length > 3 && (
                <Link to="/matters" class="text">
                  全部 {openMatters.value.length} 件
                </Link>
              )}
            </div>
          )}
        </div>
        <div class="sheet">
          <Capture title="刚看到什么？" />
          <p class="note foot">
            攒了很多条？<Link to="/pour">一次倒进来</Link>
          </p>
        </div>
      </section>
      <BackupLine />
    </main>
  );
}

/** 攒多了又很久没备份，才在页面最底下提一句 */
function BackupLine() {
  const last = settings.value.backedUp;
  const n = bags.value.length;
  if (DEMO || n < 20 || (last && daysBetween(dayOf(last), today.value) < 30)) return null;
  return (
    <p class="note backup-line">
      已经有 {n} 只了，{last ? `上次备份是${sayAgo(dayOf(last), today.value)}` : '还没有备份过'}。内容只在这个浏览器里，<Link to="/data">导出一份</Link>更放心。
    </p>
  );
}

function Hanging({ b, i, done }: { b: Bag; i: number; done: boolean }) {
  const last = b.log.findLast((x) => x.k === 'open');
  const today_ = last && dayOf(last.t) === today.value ? last : null;
  const state = !done ? '' : b.state === 'rest' ? '放下了' : today_?.k === 'open' ? (today_.ok ? '想起来了' : '没想起来') : '今天先不拆';
  return (
    <li class={`hang n${i % 5} ${done ? 'is-done' : ''}`}>
      <a href={done ? `#/b/${b.id}` : `#/open/${b.id}`}>
        <span class="swing">
          <Pouch follow id={b.id} open={done && !!today_} used={b.log.filter((x) => x.k === 'use').length} rest={b.state === 'rest'} />
        </span>
        <span class="tag">
          <Badge b={b} />
          <CueText b={b} />
        </span>
        <span class="note">{done ? `${state}，${b.state === 'rest' ? '不再主动来' : `${sayDate(b.due, today.value)}再来`}` : whyToday(b, pickContext.value)}</span>
      </a>
    </li>
  );
}

function Welcome({ onLeave }: { onLeave: () => void }) {
  const n = bags.value.length;
  return (
    <main id="main" tabIndex={-1} class="home welcome">
      <section class="intro">
        {n ? (
          <>
            <h1>{n < 3 ? '再装两三只，就能试了。' : '够了，试一试。'}</h1>
            <p class="lead">
              {n < 3 ? '装几只说不同事情的，然后' : ''}
              说一件你手头的事，不用提炼关键词，看哪只会自己找上来。
            </p>
            <div class="row intro-next">
              <Link to="/matters" class={`btn ${n < 3 ? '' : 'main'}`}>
                说一件手头的事
              </Link>
              <button type="button" class="text" onClick={onLeave}>
                先装到这里
              </button>
            </div>
          </>
        ) : (
          <>
            <h1>
              收藏只是装进去。
              <br />
              到时候，还得拆得开。
            </h1>
            <p class="lead">贴一段打动过你的话，写上什么时候会用到它。到了那个日子，或者你说起手头类似的事，它就会出来。</p>
          </>
        )}
        <div class="intro-pouches" aria-hidden="true">
          {n ? (
            n > 1 && bags.value.slice(-5).map((b) => <Pouch id={b.id} key={b.id} class="settle" />)
          ) : (
            <>
              <Pouch id="intro-3" />
              <Pouch id="intro-11" open />
              <Pouch id="intro-19" />
            </>
          )}
        </div>
        {!n && (
          <p class="note">
            内容只存在这个浏览器里，不上传。它不会弹通知，打开这一页就能看到今天来的几只。
            {!DEMO && (
              <>
                <br />
                想先看看用了三周是什么样？<a href="?demo">打开示例</a>，和你的内容分开存放。
              </>
            )}
          </p>
        )}
      </section>
      <section class="sheet">
        <Capture big title={n ? '再装一只' : '先装一只'} />
        <p class="note foot">
          以前攒了很多条？<Link to="/pour">一次倒进来</Link>
        </p>
      </section>
    </main>
  );
}
