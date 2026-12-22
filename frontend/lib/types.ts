export type AgeBand = "child" | "teen" | "adult" | "unknown";
export type MaturityMode = "normal" | "teen" | "adult";
export type LocaleCode = "en";
export type RotationMode = "single" | "random" | "sequential" | "weighted" | "manual";
export type MoodMode = "single" | "mix" | "surprise";
export type DeviceMode = "pass_the_phone" | "multi_device" | "tv_display";

export type RelationshipType =
  | "friends"
  | "best_friends"
  | "partners"
  | "spouses"
  | "siblings"
  | "parent_child"
  | "child_parent"
  | "relatives"
  | "colleagues"
  | "acquaintances"
  | "unspecified";

export interface UserAccount {
  id: string;
  username: string;
  email: string | null;
  display_name: string;
  is_guest_account: boolean;
  is_reviewer: boolean;
}

export interface PlayerProfile {
  id: string;
  display_name: string;
  age: number | null;
  age_band: AgeBand;
  adult_verified: boolean;
  avatar_token: string;
  preferred_locale: LocaleCode;
  interests: string[];
  comfort_boundaries: {
    excluded_topics?: string[];
    max_intensity?: number;
    allow_physical_contact?: boolean;
  };
  is_guest_profile: boolean;
  is_archived: boolean;
  created_at: string;
}

export interface PlayerRelationship {
  id: string;
  player_a: string;
  player_b: string;
  label_a_to_b: RelationshipType;
  label_b_to_a: RelationshipType;
  additional_labels: RelationshipType[];
  confirmation_state: "unconfirmed" | "confirmed" | "declined";
  visibility: "private" | "group";
}

export interface SavedGroup {
  id: string;
  name: string;
  default_config: Record<string, unknown>;
  players: PlayerProfile[];
  last_used_at: string | null;
  created_at: string;
}

export interface GameDefinition {
  slug: string;
  name: string;
  tagline: string;
  description: string;
  min_players: number;
  max_players: number;
  supports_offline: boolean;
  supports_pass_and_play: boolean;
  supports_multi_device: boolean;
  supports_adult: boolean;
  accent_color: string;
  approved_counts?: Record<MaturityMode, number>;
}

export interface SessionPlayer {
  id: string;
  source_profile_id: string | null;
  display_name: string;
  age_snapshot: number | null;
  age_band_snapshot: AgeBand;
  adult_confirmed: boolean;
  turn_count: number;
  targeted_count: number;
  score: number;
  seat_order: number;
  is_active: boolean;
}

export interface GameRoundPublic {
  id: string;
  round_number: number;
  game_slug: string;
  status: "SELECTING" | "PRESENTED" | "COLLECTING" | "REVEAL" | "COMPLETED" | "SKIPPED";
  active_player_id: string | null;
  target_player_id: string | null;
  rendered_payload: {
    prompt_kind?: string;
    prompt_text?: string;
    secondary_text?: string;
    options?: string[];
    timer_hint_seconds?: number | null;
    maturity_bucket?: MaturityMode;
    targeting_type?: string;
    physical_contact_type?: string;
    optional_contact_notice?: string | null;
    relationship_badge?: string | null;
    selected_mood?: string;
    mood_label?: string;
    is_surprise_round?: boolean;
    surprise_event?: string | null;
    handoff_required?: boolean;
    handoff_player_id?: string | null;
    handoff_player_name?: string | null;
    [key: string]: unknown;
  };
  public_state: Record<string, unknown>;
  allowed_actions: string[];
  deadline_at: string | null;
}

export interface GameSessionSnapshot {
  id: string;
  status: "DRAFT" | "READY" | "ACTIVE" | "PAUSED" | "COMPLETED" | "ABANDONED";
  device_mode: DeviceMode;
  maturity_mode: MaturityMode;
  locale: LocaleCode;
  rotation_mode: RotationMode;
  mood_mode?: MoodMode;
  selected_moods?: string[];
  round_limit: number | null;
  current_round_number: number;
  current_game_slug: string | null;
  state_revision: number;
  configuration: Record<string, unknown>;
  players: SessionPlayer[];
  current_round: GameRoundPublic | null;
  results: Record<string, unknown> | null;
  started_at: string | null;
  completed_at: string | null;
}
