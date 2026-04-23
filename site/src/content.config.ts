import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const articleSchema = z.object({
  title: z.string(),
  description: z.string(),
  slug: z.string(),
  cluster: z.string(),
  content_type: z.string(),
  products: z.array(z.string()).optional(),
  tags: z.array(z.string()).optional(),
  date: z.string(),
});

const CLUSTERS = [
  'reverb','compressor','eq','synth','bundle','mastering','delay',
  'saturation','distortion','modulation','vocal','drums','piano',
  'daw-specific','genre','deals','general'
];

// Define all clusters — glob loader handles missing dirs gracefully
export const collections = Object.fromEntries(
  CLUSTERS.map(cluster => [
    cluster,
    defineCollection({
      loader: glob({ pattern: '**/*.md', base: `./src/content/${cluster}` }),
      schema: articleSchema,
    }),
  ])
);
