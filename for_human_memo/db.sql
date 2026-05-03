create schema psinfo;

-- パスワード管理TBL
create table psinfo.master (
    id            serial  primary key,
    aid           int     not null,
    title         text    not null,
    userword      text    not null,
    psword        text    not null,
    site          text,
    memo          text,
    deleted_count int     not null default 0
);
alter table psinfo.master add constraint fk_master_aid foreign key (aid) references public.accounts(id); 
alter table psinfo.master add constraint uq_master_title unique (aid, title, deleted_count);

-- deteled count の使い方
-- 0: 削除されていない状態
-- 1以上: 削除されている状態
-- 削除時、deleted_countに1以上の値を設定する。同一titleで1以上の値が既に存在する場合には、1以上で重複しない最小値で更新する。

