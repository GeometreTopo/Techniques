-- Fiches de l'entreprise : structure seulement, aucune donnée.
-- RLS activée sans aucune politique : les clés publiques (anon, authenticated) ne lisent rien.
create schema if not exists entreprise;

create table if not exists entreprise.demandes (
  id text primary key check (id ~ '^DEM-\d{4}-\d{3}$'),
  statut text not null default 'nouvelle'
    check (statut in ('nouvelle','qualifiee','rdv_planifie','devis_a_faire','transformee','fermee')),
  fiche jsonb not null,
  cree_le timestamptz not null default now()
);

create table if not exists entreprise.dossiers (
  id text primary key check (id ~ '^DOS-\d{4}-\d{3}$'),
  id_demande text references entreprise.demandes(id),
  statut text not null default 'devis_a_envoyer'
    check (statut in ('devis_a_envoyer','devis_envoye','accepte','en_cours','livre','clos')),
  fiche jsonb not null,
  cree_le timestamptz not null default now()
);

create table if not exists entreprise.creneaux (
  id bigint generated always as identity primary key,
  debut timestamptz not null,
  fin timestamptz not null check (fin > debut),
  type text not null check (type in ('appel','visite')),
  statut text not null default 'libre' check (statut in ('libre','reserve','bloque')),
  id_demande text references entreprise.demandes(id)
);

create table if not exists entreprise.echanges (
  id bigint generated always as identity primary key,
  canal text not null,
  sens text not null check (sens in ('entrant','sortant')),
  resume text not null,
  relu_par_proprietaire boolean not null default false,
  id_demande text references entreprise.demandes(id),
  id_dossier text references entreprise.dossiers(id),
  cree_le timestamptz not null default now()
);

alter table entreprise.demandes enable row level security;
alter table entreprise.dossiers enable row level security;
alter table entreprise.creneaux enable row level security;
alter table entreprise.echanges enable row level security;
