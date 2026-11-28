import { useEffect } from "react";

import { FloatingWhatsAppButton } from "../components/website/FloatingWhatsAppButton";
import { CLINIC_NAME } from "../constants";
import { clinic } from "../content/clinic";
import { pingHealth } from "../services/api";
import "../styles/website.css";

export function WebsitePage({ onOpenChat }: { onOpenChat: () => void }) {
  useEffect(() => pingHealth(), []);

  return (
    <div className="site">
      <header className="site-header">
        <h1>
          <span aria-hidden="true">🦷 </span>
          {CLINIC_NAME}
        </h1>
      </header>
      <main>
        <section className="hero">
          <h2>{clinic.tagline}</h2>
          <p>{clinic.intro}</p>
        </section>

        <section aria-labelledby="services">
          <h2 id="services">Our services</h2>
          <div className="cards">
            {clinic.services.map((group) => (
              <article key={group.category} className="card">
                <h3>{group.category}</h3>
                <ul>
                  {group.items.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </article>
            ))}
          </div>
        </section>

        <section className="visit" aria-labelledby="visit">
          <h2 id="visit">Visit us</h2>
          <table>
            <caption>Opening hours</caption>
            <tbody>
              {clinic.hours.map((row) => (
                <tr key={row.day}>
                  <th scope="row">{row.day}</th>
                  <td>{row.time}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <address>
            <p>{clinic.address}</p>
            <p>Phone: {clinic.phones.join(", ")}</p>
          </address>
        </section>
      </main>
      <FloatingWhatsAppButton onOpen={onOpenChat} />
    </div>
  );
}
