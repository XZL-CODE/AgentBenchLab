/** 对 IndexedDB 的一层薄封装。每次写入都等事务真正落盘才算成功。 */

export type Store = 'bags' | 'matters' | 'meta';

export type Op =
  | { do: 'put'; store: Store; value: unknown; key?: string }
  | { do: 'del'; store: Store; key: string }
  /**
   * 在同一个事务里读出最新的一份、改、再写回。两个标签页同时改同一条时，
   * 后写的会在先写的基础上改，不会整份盖掉。返回 null 表示不写。
   */
  | { do: 'edit'; store: 'bags' | 'matters'; key: string; change: (now: never) => unknown };

export class DB {
  private db: IDBDatabase;
  readonly name: string;

  private constructor(db: IDBDatabase, name: string) {
    this.db = db;
    this.name = name;
    db.onversionchange = () => db.close();
  }

  static open(name: string): Promise<DB> {
    return new Promise((resolve, reject) => {
      const req = indexedDB.open(name, 1);
      req.onupgradeneeded = () => {
        const db = req.result;
        if (!db.objectStoreNames.contains('bags')) db.createObjectStore('bags', { keyPath: 'id' });
        if (!db.objectStoreNames.contains('matters')) db.createObjectStore('matters', { keyPath: 'id' });
        if (!db.objectStoreNames.contains('meta')) db.createObjectStore('meta');
      };
      req.onsuccess = () => resolve(new DB(req.result, name));
      req.onerror = () => reject(req.error ?? new Error('打不开本机数据库'));
      req.onblocked = () => reject(new Error('另一个标签页正占用着数据库，请关掉它再试'));
    });
  }

  static remove(name: string): Promise<void> {
    return new Promise((resolve, reject) => {
      const req = indexedDB.deleteDatabase(name);
      req.onsuccess = () => resolve();
      req.onerror = () => reject(req.error ?? new Error('删除失败'));
      req.onblocked = () => reject(new Error('另一个标签页还开着，请关掉它再试'));
    });
  }

  all<T>(store: Store): Promise<T[]> {
    return new Promise((resolve, reject) => {
      const req = this.db.transaction(store).objectStore(store).getAll();
      req.onsuccess = () => resolve(req.result as T[]);
      req.onerror = () => reject(req.error);
    });
  }

  get<T>(store: Store, key: string): Promise<T | undefined> {
    return new Promise((resolve, reject) => {
      const req = this.db.transaction(store).objectStore(store).get(key);
      req.onsuccess = () => resolve(req.result as T | undefined);
      req.onerror = () => reject(req.error);
    });
  }

  /** 一组改动要么全部写入，要么全部不写。返回每个 edit 最后写进去的样子；没写的是 null */
  write(ops: Op[]): Promise<Map<string, unknown>> {
    const result = new Map<string, unknown>();
    if (!ops.length) return Promise.resolve(result);
    return new Promise((resolve, reject) => {
      const tx = this.db.transaction([...new Set(ops.map((o) => o.store))], 'readwrite', { durability: 'strict' });
      tx.oncomplete = () => resolve(result);
      tx.onerror = () => reject(tx.error ?? new Error('写入失败'));
      tx.onabort = () => reject(tx.error ?? new Error('写入被中止'));
      for (const o of ops) {
        const s = tx.objectStore(o.store);
        if (o.do === 'del') s.delete(o.key);
        else if (o.do === 'edit') {
          const req = s.get(o.key);
          req.onsuccess = () => {
            const next = req.result === undefined ? null : o.change(req.result as never);
            result.set(o.key, next ?? null);
            if (next) s.put(next);
          };
        } else if (o.store === 'meta') s.put(o.value, o.key);
        else s.put(o.value);
      }
    });
  }

  clear(): Promise<void> {
    return new Promise((resolve, reject) => {
      const tx = this.db.transaction(['bags', 'matters', 'meta'], 'readwrite', { durability: 'strict' });
      tx.oncomplete = () => resolve();
      tx.onerror = () => reject(tx.error);
      for (const s of ['bags', 'matters', 'meta']) tx.objectStore(s).clear();
    });
  }

  close(): void {
    this.db.close();
  }
}
