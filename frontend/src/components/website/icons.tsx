// Line icons drawn for the website (DESIGN.md). Decorative: the text beside them carries meaning.
import type { ReactNode } from "react";

function Icon({ size = 20, children }: { size?: number; children: ReactNode }) {
  return (
    <svg
      className="icon"
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {children}
    </svg>
  );
}

const TOOTH =
  "M7.5 3C5 3 3.5 5 3.5 7.6c0 2 .9 3.1 1.5 4.9.6 1.9.5 3.5 1.1 5.7.4 1.6 1 2.8 1.9 2.8 1.5 0 1.2-2.6 1.9-4.6.4-1.1 1-1.7 2.1-1.7s1.7.6 2.1 1.7c.7 2 .4 4.6 1.9 4.6.9 0 1.5-1.2 1.9-2.8.6-2.2.5-3.8 1.1-5.7.6-1.8 1.5-2.9 1.5-4.9C20.5 5 19 3 16.5 3c-1.8 0-2.7 1-4.5 1S9.3 3 7.5 3Z";

export const ToothIcon = ({ size }: { size?: number }) => (
  <Icon size={size}>
    <path d={TOOTH} />
  </Icon>
);

export const PhoneIcon = () => (
  <Icon>
    <path d="M5 4h3.5l2 5-2.5 1.5a11 11 0 0 0 5.5 5.5L15 13.5l5 2V19a2 2 0 0 1-2.2 2A16 16 0 0 1 3 6.2 2 2 0 0 1 5 4Z" />
  </Icon>
);

export const PinIcon = () => (
  <Icon>
    <path d="M12 21s-7-5.7-7-11.5a7 7 0 0 1 14 0C19 15.3 12 21 12 21Z" />
    <circle cx="12" cy="9.5" r="2.5" />
  </Icon>
);

export const ClockIcon = () => (
  <Icon>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 7v5l3.5 2" />
  </Icon>
);

export const CalendarIcon = () => (
  <Icon>
    <rect x="3.5" y="5" width="17" height="16" rx="2" />
    <path d="M3.5 10h17M8 3v4M16 3v4M9 15.5l2 2 4-4" />
  </Icon>
);

export const ArrowIcon = () => (
  <Icon size={16}>
    <path d="M7 17 17 7M8 7h9v9" />
  </Icon>
);

const PulseIcon = () => (
  <Icon size={22}>
    <path d="M3 12h4l2.5-6 4 12 2.5-6h5" />
  </Icon>
);

const SparkleIcon = () => (
  <Icon size={22}>
    <path d="M11 4l1.8 5.2L18 11l-5.2 1.8L11 18l-1.8-5.2L4 11l5.2-1.8ZM18.5 16v4M16.5 18h4" />
  </Icon>
);

const ShieldIcon = () => (
  <Icon size={22}>
    <path d="M12 3 5 6v5c0 4.6 2.9 8.2 7 10 4.1-1.8 7-5.4 7-10V6Z" />
    <path d="m9 12 2.2 2.2L15.5 10" />
  </Icon>
);

const UrgentIcon = () => (
  <Icon size={22}>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 8v8M8 12h8" />
  </Icon>
);

const DegreeIcon = () => (
  <Icon size={22}>
    <path d="M2.5 9 12 4.5 21.5 9 12 13.5ZM6.5 11v5c1.5 1.7 3.4 2.5 5.5 2.5s4-.8 5.5-2.5v-5M21.5 9v5" />
  </Icon>
);

const CourseIcon = () => (
  <Icon size={22}>
    <circle cx="12" cy="9" r="5.5" />
    <path d="M8.8 13.5 7.5 21l4.5-2.5 4.5 2.5-1.3-7.5" />
  </Icon>
);

const StudyIcon = () => (
  <Icon size={22}>
    <path d="M12 6.5C10 5 7 4.5 3.5 5v13c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5Zm0 0v13" />
  </Icon>
);

export const CREDENTIAL_ICONS: Record<string, ReactNode> = {
  degree: <DegreeIcon />,
  course: <CourseIcon />,
  study: <StudyIcon />,
};

export const SERVICE_ICONS: Record<string, ReactNode> = {
  "Pain Relief": <PulseIcon />,
  Cosmetic: <SparkleIcon />,
  "Teeth Replacement": <ToothIcon size={22} />,
  Preventive: <ShieldIcon />,
  Emergency: <UrgentIcon />,
};
