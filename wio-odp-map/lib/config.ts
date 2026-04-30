// =============================================================================
// CONFIG — change DATASET_ID to point at a different ODP dataset of the same
// shape (tabular dataset with `name`, `description`, and a WKT/WKB `geometry`
// column).
//
// PRIMARY: "Task 1 AI-Jo" (collection 3c89e6b1-6bae-4b4f-83c3-4cbcec908e09)
// FALLBACK: original "WIO Sainte Marie Channel — Whales & Co." dataset, kept
//           for easy revert. Swap it into DATASET_ID below if the primary
//           becomes unavailable.
// =============================================================================
export const DATASET_ID = "f80d34db-c75e-4fa9-8f1b-f25290890dfd";

export const FALLBACK_DATASET_ID = "544c324d-3bee-4bc4-bba7-2acc43b601de";

export const ODP_BASE_URL = "https://api.hubocean.earth";
