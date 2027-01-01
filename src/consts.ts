export const SITE = {
  title: 'Andrew Brook',
  description:
    'Notes on building software — libraries, agents, benchmarks, and what the data actually said.',
  author: 'Andrew Brook',
  url: 'https://andrewbrook.dev',
  github: 'https://github.com/AndyFooBlah',
  linkedin: 'https://www.linkedin.com/in/andrewbrook/',
};

/** Themes group the projects page, in display order. */
export const THEMES = [
  {
    id: 'voice',
    title: 'Voice AI applications',
    blurb: 'Real-time spoken conversation apps built on the Gemini Live API.',
  },
  {
    id: 'libraries',
    title: 'Libraries & utilities',
    blurb: 'Reusable packages extracted from the applications above.',
  },
  {
    id: 'agents',
    title: 'Agents & data',
    blurb: 'Agents that answer questions over real data pipelines.',
  },
  {
    id: 'evaluation',
    title: 'Benchmarks & evaluation',
    blurb: 'Measuring what models and agents actually get right.',
  },
  {
    id: 'analysis',
    title: 'Data analysis',
    blurb: 'Public records, counted carefully enough to tell a signal from noise.',
  },
  {
    id: 'simulation',
    title: 'Simulations & games',
    blurb: 'Small worlds with rules, run long enough to see what the rules actually do.',
  },
  {
    id: 'media',
    title: 'Photo & video',
    blurb: 'Making something from pictures that were never meant to be a project.',
  },
  {
    id: 'history',
    title: 'History',
    blurb: 'Stories of the past told through its own records.',
  },
  {
    id: 'site',
    title: 'This site',
    blurb: '',
  },
] as const;

export type ThemeId = (typeof THEMES)[number]['id'];

export interface Project {
  name: string;
  url: string;
  blurb: string;
  theme: ThemeId;
  lang?: string;
  /** Published packages / live deployments worth linking. */
  links?: { label: string; url: string }[];
  /** Short qualifier shown after the repo link, e.g. 'private for now'. */
  note?: string;
}

/**
 * Public projects. `repos:` slugs in post frontmatter resolve through this,
 * so a post automatically links to its code and appears under the project.
 */
export const REPOS: Record<string, Project> = {
  carbot: {
    name: 'CarBot',
    url: 'https://github.com/AndyFooBlah/CarBot',
    blurb:
      'A voice-first AI companion for car rides with kids — answers questions, tells jokes, builds a memory of the family over time, and emails parents a recap after each drive.',
    theme: 'voice',
    lang: 'TypeScript',
  },
  legacybot: {
    name: 'LegacyBot / BiographyBot',
    url: 'https://github.com/AndyFooBlah/LegacyBot',
    blurb:
      'Voice-first life-story preservation: conducts empathetic real-time interviews with a storyteller, then transcribes and organizes their narrative for the family archive.',
    theme: 'voice',
    lang: 'TypeScript',
    links: [{ label: 'biographybot.com', url: 'https://biographybot.com' }],
  },
  nl2time: {
    name: 'nl2time',
    url: 'https://github.com/AndyFooBlah/nl2time',
    blurb:
      'Bidirectional natural language ⇄ date/time. Parses "last week" into timezone- and locale-correct intervals and describes instants back as "9pm last night", around a deterministic JSON IR. Six languages; JS and Python.',
    theme: 'libraries',
    lang: 'TypeScript · Python',
    links: [
      { label: 'npm', url: 'https://www.npmjs.com/package/nl2time' },
      { label: 'PyPI', url: 'https://pypi.org/project/nl2time/' },
    ],
  },
  voicecommon: {
    name: 'VoiceCommon',
    url: 'https://github.com/AndyFooBlah/VoiceCommon',
    blurb:
      'A framework for voice AI web apps on Gemini Live and Firebase — session management, transcript archival, audio recording, tool integration. Extracted from LegacyBot and generalized.',
    theme: 'libraries',
    lang: 'TypeScript',
    links: [{ label: 'npm', url: 'https://www.npmjs.com/package/@andyfooblah/voice-common' }],
  },
  knowledgecommon: {
    name: 'KnowledgeCommon',
    url: 'https://github.com/AndyFooBlah/KnowledgeCommon',
    blurb:
      'Shared knowledge tools for Gemini Live voice apps: weather, maps, jokes, Wikipedia RAG, and date/time — with server-side proxying so API keys never reach the browser.',
    theme: 'libraries',
    lang: 'TypeScript',
    links: [{ label: 'npm', url: 'https://www.npmjs.com/package/@andyfooblah/knowledge-common' }],
  },
  weatherbot: {
    name: 'weatherbot',
    url: 'https://github.com/AndyFooBlah/weatherbot',
    blurb:
      'Personal weather data end to end: Ambient Weather Network ingestion into Cloud SQL Postgres, queried in natural language by an ADK agent over MCP Toolbox.',
    theme: 'agents',
    lang: 'Python',
  },
  'weatherbot-app': {
    name: 'weatherbot-app',
    url: 'https://github.com/AndyFooBlah/weatherbot-app',
    blurb:
      'Mobile-first chat and voice frontend for weatherbot — React + Vite on Firebase, talking to the agent through the Gemini Live API.',
    theme: 'agents',
    lang: 'TypeScript',
  },
  'slopcodebench-revisited': {
    name: 'SlopCodeBench, revisited',
    url: 'https://github.com/AndyFooBlah/slopcodebench-revisited',
    blurb:
      'A rerun of SlopCodeBench, which measures how well AI coding agents maintain their own code, on eight current models, with tests of better prompts and teams of agents. Includes the full report and every score.',
    theme: 'evaluation',
    lang: 'Python',
    links: [
      {
        label: 'report',
        url: 'https://github.com/AndyFooBlah/slopcodebench-revisited/blob/main/results/report/slopcodebench-report.pdf',
      },
    ],
  },
  'agent-time-bench': {
    name: 'agent-time-bench',
    url: 'https://github.com/AndyFooBlah/agent-time-bench',
    blurb:
      'How well do LLM agents handle date/time in the tool calls they make and the answers they give? 10 domains × 10 scenarios, graded on both directions, across models from tiny open-weights to closed frontier.',
    theme: 'evaluation',
    lang: 'Python',
  },
  quakes: {
    name: 'Earthquake trends',
    url: 'https://github.com/AndyFooBlah/andrewbrook-dev/tree/main/scripts/quakes',
    blurb:
      'Are earthquakes near San Francisco, Los Angeles, Seattle and New York becoming more frequent or larger? Fifty years of the USGS catalog with aftershocks and swarms removed, each measure shown against its own range of ordinary variation, recomputed every week.',
    theme: 'analysis',
    lang: 'Python · JavaScript',
    links: [{ label: 'see the analysis', url: '/quakes/' }],
  },
  'grammar-garden': {
    name: 'Grammar Garden',
    url: 'https://github.com/AndyFooBlah/grammar-garden',
    blurb:
      'Plants grown from tiny L-system recipes, in a browser. Unstable shapes collapse, sunlight and soil water decide who thrives across two climates, and bees and butterflies breed the survivors — so the field evolves forms nobody designed.',
    theme: 'simulation',
    lang: 'TypeScript',
    links: [{ label: 'play it', url: 'https://andyfooblah.github.io/grammar-garden/' }],
  },
  watershed: {
    name: 'Watershed',
    url: 'https://github.com/AndyFooBlah/watershed',
    blurb:
      'A landscape-and-water sandbox in the browser. Dig channels, raise levees and build sluice gates while rain, snowmelt, erosion and growing crops respond, under five climates from monsoon to alpine.',
    theme: 'simulation',
    lang: 'TypeScript',
    links: [{ label: 'play it', url: 'https://andyfooblah.github.io/watershed/' }],
  },
  'family-lists': {
    name: 'Family Lists',
    url: 'https://github.com/AndyFooBlah/family-lists',
    blurb:
      'A shared shopping and to-do list for one household, built for getting a thought down before it slips away: one-press voice entry from an iPhone Shortcut, live sync across the family, and scoped keys so agents can read and add to the lists.',
    theme: 'agents',
    lang: 'TypeScript · JavaScript',
    links: [{ label: 'self-host it', url: 'https://github.com/AndyFooBlah/family-lists/blob/main/docs/self-hosting.md' }],
  },
  'spin-dress-up': {
    name: 'Spin-the-wheel dress-up',
    url: 'https://github.com/AndyFooBlah/spin-dress-up',
    blurb:
      'A storybook dress-up game designed by a seven-year-old. A pink-and-blue wheel with a spinning arrow decides the colors of two girls\' hair, gowns and high heels before they win the trophy at a royal ball.',
    theme: 'simulation',
    lang: 'HTML · JavaScript',
    links: [{ label: 'play it', url: 'https://spin-dress-up-game.web.app' }],
  },
  'gingerbread-house': {
    name: 'Gingerbread house in the snow',
    url: 'https://github.com/AndyFooBlah/gingerbread-house',
    blurb:
      'A first-person walk around our family\'s gingerbread house, scaled up to life size in a snowy wood. Its walls and roof wear the real house\'s photos, with the icing and candy raised in 3D, and the front door opens onto a candlelit room.',
    theme: 'simulation',
    lang: 'HTML · JavaScript',
    links: [{ label: 'play it', url: 'https://gingerbread-house-526b35.web.app' }],
  },
  'wind-spirit': {
    name: 'Wind Spirit',
    url: 'https://github.com/AndyFooBlah/wind-spirit',
    blurb:
      'A civilization sandbox where every village is run by an AI chief and the player is a spirit who sees everything and can touch almost nothing. Deterministic weekly sim, headless balance harness first.',
    theme: 'simulation',
    lang: 'TypeScript',
  },
  'handheld-timelapse': {
    name: 'handheld-timelapse',
    url: 'https://github.com/AndyFooBlah/handheld-timelapse',
    blurb:
      'Timelapses from years of casual, handheld phone photos of one view: finds the shots, aligns them to a reference, removes people, picks one a day, evens out the exposure, and orders them by date or by the height of the sun. Can retime the result to a music track.',
    theme: 'media',
    lang: 'Python',
  },
  'american-pop-history': {
    name: 'Introduction to American Pop Music',
    url: 'https://github.com/AndyFooBlah/american-pop-history',
    blurb:
      'An interactive history of American popular music in twelve eras and 116 recordings, each tied to the events and movements around it, with narrated stories, timelines, Spotify playlists and links to videos.',
    theme: 'history',
    lang: 'TypeScript',
    links: [{ label: 'visit the site', url: 'https://american-pop-history.web.app' }],
  },
  'andrewbrook-dev': {
    name: 'andrewbrook-dev',
    url: 'https://github.com/AndyFooBlah/andrewbrook-dev',
    blurb: 'The source of this site — Astro, statically built, deployed to GitHub Pages.',
    theme: 'site',
    lang: 'Astro',
  },
};

/** Upstream projects I contribute to rather than own. */
export const CONTRIBUTIONS = [
  {
    name: 'googleapis/genai-toolbox',
    url: 'https://github.com/googleapis/genai-toolbox',
    blurb: 'MCP Toolbox for Databases — an open-source MCP server for databases.',
  },
];
