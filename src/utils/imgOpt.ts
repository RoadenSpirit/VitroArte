import manifestData from "../data/imageManifest.json";

interface ImageVariant {
  url: string;
  width: number;
  height: number;
  bytes: number;
}

interface ManifestEntry {
  slug: string;
  origBytes: number;
  origWidth: number;
  origHeight: number;
  variants: Record<string, ImageVariant>;
}

const manifest = manifestData as Record<string, ManifestEntry>;

export interface OptimizedImage {
  src: string;
  srcset?: string;
  smallUrl: string;
  largeUrl: string;
  width?: number;
  height?: number;
}

export function getOptImage(originalPath: string): OptimizedImage {
  const entry = manifest[originalPath];
  if (!entry) {
    return {
      src: originalPath,
      smallUrl: originalPath,
      largeUrl: originalPath,
    };
  }

  const keys = Object.keys(entry.variants)
    .map(Number)
    .sort((a, b) => a - b);
  const smallest = entry.variants[String(keys[0])];
  const largest = entry.variants[String(keys[keys.length - 1])];
  const srcset = keys
    .map((k) => {
      const v = entry.variants[String(k)];
      return `${v.url} ${v.width}w`;
    })
    .join(", ");

  return {
    src: largest.url,
    srcset: keys.length > 1 ? srcset : undefined,
    smallUrl: smallest.url,
    largeUrl: largest.url,
    width: largest.width,
    height: largest.height,
  };
}
