create extension if not exists "pgcrypto";

create table if not exists users (
    id uuid primary key default gen_random_uuid(),
    name text not null,
    email text,
    created_at timestamptz not null default now()
);

create table if not exists reference_concepts (
    id uuid primary key default gen_random_uuid(),
    title text not null,
    description text not null,
    created_at timestamptz not null default now()
);

create table if not exists sessions (
    id uuid primary key default gen_random_uuid(),
    user_id uuid references users(id) on delete set null,
    reference_concept_id uuid references reference_concepts(id) on delete set null,
    created_at timestamptz not null default now()
);

create table if not exists audio_files (
    id uuid primary key default gen_random_uuid(),
    user_id uuid references users(id) on delete set null,
    session_id uuid references sessions(id) on delete cascade,
    file_name text,
    mime_type text,
    duration_seconds numeric,
    created_at timestamptz not null default now()
);

create table if not exists transcripts (
    id uuid primary key default gen_random_uuid(),
    audio_file_id uuid unique references audio_files(id) on delete cascade,
    transcript_text text not null,
    engine text,
    created_at timestamptz not null default now()
);

create table if not exists semantic_similarity (
    id uuid primary key default gen_random_uuid(),
    transcript_id uuid references transcripts(id) on delete cascade,
    reference_concept_id uuid references reference_concepts(id) on delete cascade,
    similarity_score numeric not null,
    feedback text,
    created_at timestamptz not null default now()
);

create table if not exists filler_word_stats (
    id uuid primary key default gen_random_uuid(),
    transcript_id uuid unique references transcripts(id) on delete cascade,
    filler_count integer not null default 0,
    filler_rate numeric not null default 0,
    created_at timestamptz not null default now()
);

create table if not exists audio_features (
    id uuid primary key default gen_random_uuid(),
    audio_file_id uuid unique references audio_files(id) on delete cascade,
    pause_ratio numeric,
    rms_energy numeric,
    words_per_minute numeric,
    duration_seconds numeric,
    created_at timestamptz not null default now()
);

create table if not exists evaluation_results (
    id uuid primary key default gen_random_uuid(),
    audio_file_id uuid references audio_files(id) on delete set null,
    reference_concept_id uuid references reference_concepts(id) on delete set null,
    user_name text,
    topic text,
    score numeric not null,
    label text not null,
    feedback text,
    payload jsonb,
    created_at timestamptz not null default now()
);

create table if not exists reports (
    id uuid primary key default gen_random_uuid(),
    evaluation_result_id uuid unique references evaluation_results(id) on delete cascade,
    file_name text,
    generated_at timestamptz not null default now()
);
