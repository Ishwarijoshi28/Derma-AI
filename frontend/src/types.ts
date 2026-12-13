export interface User {
  id: number;
  username: string;
  email: string;
  patient_id: string;
  age: number;
  skin_type: string;
  hair_type: string;
  gender: string;
  medical_history?: string;
  profile_picture?: string;
  email_verified: boolean;
  is_admin: boolean;
  dark_mode: boolean;
  language: string;
  created_at: string;
}

export interface BoundingBox {
  x: number;
  y: number;
  w: number;
  h: number;
  class: string;
  confidence: number;
}

export interface SkinAnalysis {
  acne_conf: number;
  pimples_conf: number;
  blackheads_conf: number;
  whiteheads_conf: number;
  pigmentation_conf: number;
  dark_spots_conf: number;
  tanning_conf: number;
  redness_conf: number;
  pores_conf: number;
  wrinkles_conf: number;
  uneven_conf: number;
  bounding_boxes: BoundingBox[];
  heatmap_data?: string;
}

export interface HairConditionDetail {
  confidence: number;
  severity: string;
}

export interface HairAnalysis {
  dandruff: HairConditionDetail;
  thinning: HairConditionDetail;
  loss: HairConditionDetail;
  dryness: HairConditionDetail;
  oily_scalp: HairConditionDetail;
  split_ends: HairConditionDetail;
  receding_hairline: HairConditionDetail;
}

export interface ProductItem {
  name: string;
  price?: string | null;
  price_usd?: string | null;
  price_inr?: string | null;
  source_currency?: 'USD' | 'INR' | null;
  exchange_rate_usd_to_inr?: number | null;
  exchange_rate_date?: string | null;
  exchange_rate_source?: string | null;
  currency_status?: 'converted' | 'rate_unavailable' | 'unavailable';
  rating?: number;
  benefit?: string;
  image?: string;
}

export interface RecommendationItem {
  category: string;
  problem: string;
  causes: string[];
  to_avoid: string[];
  home_remedies: string[];
  ingredients: string[];
  products:
    | {
        premium?: ProductItem[];
        affordable?: ProductItem[];
      }
    | string[];
}

export interface ScanSummary {
  id: number;
  user_id: number;
  created_at: string;
  skin_health_score: number;
  hair_health_score: number;
  image_front?: string;
  image_top_scalp?: string;
}

export interface ScanDetail {
  id: number;
  user_id: number;
  created_at: string;
  skin_health_score: number;
  hair_health_score: number;
  images: {
    front?: string;
    left?: string;
    right?: string;
    left_profile?: string;
    right_profile?: string;
    hairline?: string;
    top_scalp?: string;
  };
  skin_analysis?: SkinAnalysis;
  hair_analysis?: HairAnalysis;
  recommendations: RecommendationItem[];
  skin_model_backend?: string;
  hair_model_backend?: string;
  is_trained_ml?: boolean;
  analysis_disclaimer?: string;
  multi_angle_analysis?: {
    regional_findings?: {
      region: string;
      label: string;
      status: 'detected' | 'clear' | 'unable_to_assess';
      region_pixels?: number;
      findings: { condition: string; severity: 'Low' | 'Mild' | 'Moderate' | 'High'; ratio: number }[];
      summary: string;
    }[];
    [key: string]: any;
  };
}

export interface RoutineStep {
  step: number;
  time?: string;
  day?: string;
  category: string;
  product: ProductItem;
  instruction: string;
}

export interface RoutineResponse {
  morning: RoutineStep[];
  night: RoutineStep[];
  weekly: RoutineStep[];
  focus_areas: string[];
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  source?: string;
}

export interface AnalyticsSummary {
  total_users: number;
  total_scans: number;
  avg_skin_score: number;
  avg_hair_score: number;
  model_accuracy: number;
}
