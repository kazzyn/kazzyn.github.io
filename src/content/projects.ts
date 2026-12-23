// Real projects, from GitHub (noicetiful, plus repos where Ethan is a collaborator).
// Web work sits on the monitor, apps on the phone. Strongest first.
export interface Project {
  id: string;
  name: string;
  /** Phone only: one line under the name. */
  line?: string;
  /** The problem, what I did, how it turned out. Only what the résumé, the repos or the thesis back up. */
  story: [string, string, string];
  year: string;
  stack: string[];
  /** Live site, download or repo. The button is left out when empty. */
  url: string;
  /** Monitor only: what kind of thing it is (eyebrow line), e.g. "Field app". */
  kind?: string;
  /** Monitor only: one short word for the big vertical type beside the preview. */
  word?: string;
  /** Label for the link button when it is not a live site, e.g. "Download app". */
  cta?: string;
  /** Preview in public/work. */
  img: string;
}

export const webProjects: Project[] = [
  {
    id: "ptz-tracker",
    img: "work/ptz-tracker.webp",
    name: "PTZ Tracker",
    kind: "Desktop app",
    story: [
      "Church volunteers run the camera during live services, some with little training. The shot still has to stay on whoever is speaking.",
      "The app could already follow a head when I joined. I added control through Canon's web API, an auto director that cuts on song slides, and tests against a simulated camera.",
      "It has been used at a real church service. It runs on Windows, Mac and Linux, and I cut the 2,800-line main file down to about 1,700.",
    ],
    year: "2026",
    stack: ["Python", "YOLOv8", "NDI", "Qt"],
    url: "https://github.com/jrsnleons/ptz-tracker/releases",
    cta: "Download app",
    word: "Track",
  },
  {
    id: "serve-analysis",
    img: "work/serve-analysis.webp",
    name: "Serve Analysis",
    kind: "Thesis research",
    story: [
      "Good feedback on a pickleball serve usually takes a coach. Our thesis asked if a phone could recognize the serve and say what to fix.",
      "We were a team of two. I built the Android app: it works offline, starts hands-free, reads results out loud and plays back each serve.",
      "The thesis is finished. An independent coach rated 27 of 30 results valid. On players it hadn't trained on, the model named the right serve about half the time.",
    ],
    year: "2026",
    stack: ["Python", "YOLO", "GRU", "Android"],
    url: "https://thesis-research-site.vercel.app",
    word: "Serve",
  },
  {
    id: "usp-reservations-web",
    img: "work/usp-web.webp",
    name: "USP Reservations",
    kind: "Demo site \u00b7 UI/UX",
    story: [
      "Students and staff share the same courts. Two people can't end up with the same slot, and someone still has to approve requests and check payments.",
      "I redesigned the interface, then built live booking updates, payment controls for the admins, and the database rule that blocks double bookings.",
      "It's still a demo site. You pick a court and a two-hour block, and staff can scan your QR pass at the door. Tests cover the booking flow and the database rules.",
    ],
    year: "2026",
    stack: ["Next.js", "Supabase", "GSAP", "Tailwind"],
    // The live site (reservation-system-inaks.vercel.app) returns a 500; switch back once it is up.
    url: "https://github.com/InakiVilla/ReservationSystem",
    cta: "View code",
    word: "Book",
  },
  {
    id: "fritz-reader",
    img: "work/fritz-reader.webp",
    name: "Fritz Reader",
    kind: "Hobby project",
    story: [
      "Reading means moving your eyes along every line. A speed reader shows one word at a time in the same spot, so they can stay still.",
      "I lined up every word on one red letter, made long words shrink to fit, and added longer pauses at commas and full stops.",
      "It's live. Paste any text and read at 60 to 1,500 words a minute. This is my second version, a month after a much simpler one.",
    ],
    year: "2026",
    stack: ["React", "GSAP", "Tailwind"],
    url: "https://grand-kangaroo-3d9176.netlify.app/",
    word: "Read",
  },
];

export const mobileProjects: Project[] = [
  {
    id: "pasabay",
    img: "work/pasabay.webp",
    name: "Pasabay",
    line: "Shared rides, shared costs, better commutes. 2nd place at HackUSC.",
    story: [
      "Some students drive to campus with empty seats while others on the same route are still looking for a ride.",
      "In a team of three, I built the live matching, seat limits and fare split, and designed the driver and passenger screens with their live maps.",
      "We won 2nd place at HackUSC 2026. It's still a prototype: GCash payments and school ID checks aren't connected yet.",
    ],
    year: "2026",
    stack: ["Expo", "Express", "Postgres"],
    url: "https://pasabay-ten.vercel.app/",
  },
  {
    id: "usp-reservations",
    img: "work/usp-phone.webp",
    name: "USP Reservations",
    line: "Book a school court from your phone and get a QR pass. UI/UX design.",
    story: [
      "Booking a court means choosing a place, a date and a time, which is a lot to fit on a small screen.",
      "I redesigned it as a single column with a photo of each court, a menu that slides up, and no text smaller than 14px.",
      "It's still a demo. Your pass shows up with a QR code once staff approve the booking. Screen readers and keyboards work on every choice.",
    ],
    year: "2026",
    stack: ["Next.js", "Supabase", "GSAP"],
    // The live site (reservation-system-inaks.vercel.app) returns a 500; switch back once it is up.
    url: "https://github.com/InakiVilla/ReservationSystem",
    cta: "View code",
  },
  {
    id: "prophetize",
    img: "work/prophetize.webp",
    name: "Prophetize",
    line: "Prediction markets with virtual coins: forecast real events, climb the leaderboard.",
    story: [
      "Prediction markets usually run on real money. Prophetize keeps the forecasting and the leaderboard, but uses virtual coins.",
      "In a team of three, I made most of the commits, including the notifications, the automatic market results and the portfolio chart.",
      "Version 1.0 was finished in May 2026. Finished markets settle on their own every hour, and players get a notification with the result.",
    ],
    year: "2026",
    stack: ["Expo", "React Native", "Supabase"],
    url: "https://github.com/noicetiful/Prophetize",
    cta: "View code",
  },
];

export const me = {
  name: "Ethan Job T. Leones",
  role: "Frontend developer",
  photo: "about/ethan.webp",
  bio: "I'm a third-year computer science student in Cebu, Philippines. I start from a real problem and build something people can use: a camera that follows the speaker, a court you book from your phone, a ride home you share.",
  facts: [
    ["Studying", "University of San Carlos, class of 2027"],
    ["2nd place", "HackUSC 2026, with Pasabay"],
    ["Work", "Student immersion at Lexmark, 2024"],
    ["Works in", "TypeScript, React, Next.js, Python, SQL"],
  ] as [string, string][],
  // Made from the résumé with the phone number taken out.
  resume: "about/ethan-leones-resume.pdf",
};

export const contact = {
  email: "ethanleones36@gmail.com",
  links: [
    { label: "LinkedIn", href: "https://www.linkedin.com/in/ethan-leones-3a98a538b" },
    { label: "Résumé (PDF)", href: me.resume },
  ],
};
