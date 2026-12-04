import strainData from "./strains.json";
import stockistData from "./stockists.json";
import releaseData from "./releases.json";
import stockistSourceData from "./stockist-source.json";

export type ProfileStatus = "complete" | "verification";

export interface CommercialDetails {
  thc: string;
  thcNote: string;
  packSizes: string[];
  packNote: string;
}

export interface Strain {
  id: string;
  name: string;
  path: string;
  collections: string[];
  genetics: string;
  type: string;
  description: string;
  terpenes: string[];
  flavors: string[];
  image: string | null;
  labReports: string[];
  source: string;
  legacyNumber: string | null;
  aliases?: string[];
  legacyAnchors?: string[];
  legacyVariants?: Strain[];
  archiveNote?: string;
  profileStatus: ProfileStatus;
  commercial: CommercialDetails;
  sourceFacts?: Record<string, string>;
}

export interface Stockist {
  id: string;
  name: string;
  region: string;
  address: string | null;
  menuUrl: string | null;
  website?: string | null;
  source: string;
  sourceChecked: string;
  lastVerified: string | null;
  menuEvidenceSource?: string | null;
  evidence: string;
  license?: string | null;
  latitude: number;
  longitude: number;
  coordinateSource: string;
  legacyMapId: string;
  sourceNames: string[];
  sourceEntryIds: string[];
}

export interface Release {
  id: string;
  strainId: string;
  title: string;
  collection: string;
  catalogNumber: string | null;
  batchNumber: string | null;
  releaseDate: string | null;
  firstObserved: string | null;
  format: string;
  packaging: string | null;
  status: string;
  stockistIds: string[];
  source: string;
  sourceLabel: string;
  labReports: string[];
  notes: string;
  sourceDescription?: string;
  image?: string;
}

export const strains = strainData as Strain[];
export const stockists = stockistData as Stockist[];
export const stockistSource = stockistSourceData;
export const stockistDirections = (store: Stockist) =>
  `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(store.address || `${store.latitude},${store.longitude}`)}`;
export const stockistPlace = (store: Stockist) =>
  `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${store.latitude},${store.longitude}`)}`;
export const stockistLocationText = (store: Stockist) =>
  store.address ||
  `${store.region} · Map pin: ${store.latitude.toFixed(5)}, ${store.longitude.toFixed(5)}`;
export const releases: Release[] = releaseData;
export const completeStrains = strains.filter(
  (strain) => strain.profileStatus === "complete",
);
export const verificationStrains = strains.filter(
  (strain) => strain.profileStatus === "verification",
);
export const flavors = ["GAS", "CANDY", "FRUIT", "CREAM", "FUNK", "OG"];
export const collectionNames: Record<string, string> = {
  exotics: "Dada Exotics",
  daily: "Dada Daily",
};
export const strainById = (id: string) =>
  strains.find((strain) => strain.id === id)!;
export const currentReleases = releases.filter(
  (release) => release.status === "listed",
);
export const latestStrains = [
  "peach-ring-gummiez",
  "drip-n-dots",
  "warheadz",
].map(strainById);
export const collectionNumber = (strain: Strain) =>
  String(strain.legacyNumber || "—").padStart(2, "0");
export const strainReleases = (id: string) =>
  releases.filter((release) => release.strainId === id);
export const releaseStatusLabel = (status: string) =>
  ({
    listed: "RETAILER LISTED",
    catalog: "CATALOG RECORD",
    archival: "ARCHIVAL",
  })[status] || "UNCONFIRMED";
export const relatedStockists = (release: Release) =>
  stockists.filter((stockist) => release.stockistIds.includes(stockist.id));
export const formatDate = (date: string | null) =>
  date
    ? new Intl.DateTimeFormat("en-US", {
        year: "numeric",
        month: "long",
        day: "numeric",
        timeZone: "UTC",
      }).format(new Date(`${date}T00:00:00Z`))
    : "Not supplied";

export const staticRoutes = [
  { path: "/", title: "Home" },
  { path: "/strains", title: "Strain archive" },
  { path: "/drops", title: "Current drops" },
  { path: "/releases", title: "Release history" },
  { path: "/collections", title: "Collections" },
  { path: "/collections/exotics", title: "Dada Exotics" },
  { path: "/collections/daily", title: "Dada Daily" },
  { path: "/stockists", title: "Stockists" },
  { path: "/about", title: "About Dada" },
  { path: "/faq", title: "FAQ" },
  { path: "/wholesale", title: "Wholesale contact" },
];

export const legacyRedirects: Record<string, string> = {
  "/home": "/",
  "/locations": "/stockists",
  ...Object.fromEntries(
    strains.flatMap((strain) =>
      (strain.aliases || []).map((alias) => [alias, strain.path]),
    ),
  ),
};

export const allRoutes = [
  ...staticRoutes,
  ...strains.map((strain) => ({ path: strain.path, title: strain.name })),
  ...releases.map((release) => ({
    path: `/releases/${release.id}`,
    title: release.title,
  })),
];

// Verification-only records remain addressable but await full grow-team facts, so they stay out of the public sitemap.
export const canonicalRoutes = [
  ...staticRoutes,
  ...completeStrains.map((strain) => ({
    path: strain.path,
    title: strain.name,
  })),
  ...releases.map((release) => ({
    path: `/releases/${release.id}`,
    title: release.title,
  })),
];
