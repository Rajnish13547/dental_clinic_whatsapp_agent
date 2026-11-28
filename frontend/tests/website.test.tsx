import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import App from "../src/App";
import { openChat } from "./helpers";

function doctorSection() {
  render(<App />);
  return screen.getByRole("region", { name: "Meet your dentist" });
}

describe("about the doctor", () => {
  it("introduces the doctor and their role", () => {
    const section = doctorSection();
    expect(within(section).getByRole("heading", { level: 3, name: "Dr. A. Manasa" })).toBeVisible();
    expect(section).toHaveTextContent("BDS · Founder and lead dentist");
    expect(section).toHaveTextContent("founded the clinic in 2015");
    expect(section).toHaveTextContent("Hyderabad and Chennai");
    expect(section).toHaveTextContent("Do what you love, love what you do.");
  });

  it("lists the qualification and training", () => {
    const list = within(doctorSection()).getByRole("list", { name: "Qualifications and training" });
    const items = within(list).getAllByRole("listitem");
    expect(items).toHaveLength(4);
    expect(items[0]).toHaveTextContent(/BDS.*2011.*Meghana Institute of Dental Sciences, Nizamabad/);
    expect(items[1]).toHaveTextContent(/Maxicourse.*American Association of Implant Dentistry.*Dr\. Shankar Iyer/);
    expect(items[2]).toHaveTextContent(/Bioclear.*Dr\. Prateik Gupta/);
    expect(items[3]).toHaveTextContent("advanced courses");
  });

  it("claims no years of experience and no other location", () => {
    expect(doctorSection()).not.toHaveTextContent(/years|experience of|\d\+|Visakhapatnam|Vizag/i);
  });

  it("comes before the services", () => {
    render(<App />);
    const headings = screen.getAllByRole("heading", { level: 2 }).map((heading) => heading.textContent);
    expect(headings.indexOf("Meet your dentist")).toBeLessThan(headings.indexOf("Our services"));
    expect(headings).toContain("Meet your dentist");
  });
});

describe("the clinic's pictures and links", () => {
  it("shows the doctor and the reception", () => {
    const section = doctorSection();
    expect(within(section).getByRole("img", { name: "Dr. A. Manasa at their desk" })).toBeVisible();
    expect(screen.getByRole("img", { name: "Reception at Srishti Dental Clinic" })).toBeVisible();
    // No other pictures carry meaning; the logo beside the clinic name is decoration.
    expect(screen.getAllByRole("img")).toHaveLength(2);
  });

  it("uses the clinic logo in the header, footer and chat avatar", () => {
    openChat();
    for (const place of [".site-header", ".site-footer", ".chat-header .avatar"]) {
      expect(document.querySelector(`${place} img`)?.getAttribute("src")).toMatch(/logo-mark/);
    }
    expect(screen.getByRole("heading", { level: 1 })).toHaveAccessibleName("Srishti Dental Clinic");
  });

  it.each([
    ["Get directions", "https://maps.app.goo.gl/fiW9HkfxWQ7UdNx67"],
    ["Read patient reviews", "https://maps.app.goo.gl/fiW9HkfxWQ7UdNx67"],
    ["Facebook", "https://www.facebook.com/srishtidentalclinic"],
    ["Instagram", "https://www.instagram.com/srishtidentalclinic/"],
    ["YouTube", "https://www.youtube.com/@SrishtiDentalMadhapur"],
  ])("links to %s in a new tab", (name, url) => {
    render(<App />);
    const link = screen.getByRole("link", { name });
    expect(link).toHaveAttribute("href", url);
    expect(link).toHaveAttribute("target", "_blank");
    expect(link).toHaveAttribute("rel", "noreferrer");
  });
});
