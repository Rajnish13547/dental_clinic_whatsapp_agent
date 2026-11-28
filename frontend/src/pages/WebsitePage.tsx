import { useEffect, useRef } from "react";

import doctorPhoto from "../assets/clinic/doctor.webp";
import logoMark from "../assets/clinic/logo-mark.png";
import receptionPhoto from "../assets/clinic/reception.webp";
import { FloatingWhatsAppButton } from "../components/website/FloatingWhatsAppButton";
import {
  ArrowIcon,
  CalendarIcon,
  ClockIcon,
  CREDENTIAL_ICONS,
  PhoneIcon,
  PinIcon,
  SERVICE_ICONS,
} from "../components/website/icons";
import { CLINIC_NAME } from "../constants";
import { clinic } from "../content/clinic";
import { pingHealth } from "../services/api";
import "../styles/website.css";

const [mainPhone] = clinic.phones;

interface Props {
  chatOpen: boolean;
  onOpenChat: () => void;
}

export function WebsitePage({ chatOpen, onOpenChat }: Props) {
  useEffect(() => pingHealth(), []);

  // When the chat closes, focus goes back to the button that opened it.
  const floating = useRef<HTMLAnchorElement>(null);
  const book = useRef<HTMLButtonElement>(null);
  const openedByBook = useRef(false);
  const wasOpen = useRef(chatOpen);
  useEffect(() => {
    if (wasOpen.current && !chatOpen) {
      const opener = openedByBook.current ? book.current : floating.current;
      opener?.focus({ preventScroll: true });
    }
    wasOpen.current = chatOpen;
  }, [chatOpen]);

  function open(fromBook: boolean) {
    openedByBook.current = fromBook;
    onOpenChat();
  }

  return (
    <div className={`site${chatOpen ? " chat-open" : ""}`}>
      <header className="site-header">
        <div className="wrap header-row">
          <h1 className="wordmark">
            <img src={logoMark} alt="" width="44" height="44" />
            {CLINIC_NAME}
          </h1>
          <a
            className="header-call"
            href={`tel:${mainPhone.dial}`}
            aria-label={`Call the clinic on ${mainPhone.number}`}
          >
            <PhoneIcon />
            <span>{mainPhone.number}</span>
          </a>
        </div>
      </header>

      <main>
        <section className="hero">
          <div className="wrap hero-row">
            <div>
              <h2>{clinic.tagline}</h2>
              <p>{clinic.intro}</p>
              <div className="actions">
                <button ref={book} type="button" className="button primary" onClick={() => open(true)}>
                  <CalendarIcon />
                  Book an appointment
                </button>
                <a className="button secondary" href={`tel:${mainPhone.dial}`}>
                  <PhoneIcon />
                  Call {mainPhone.number}
                </a>
              </div>
              <ul className="facts">
                <li>
                  <ClockIcon />
                  {clinic.openDays}
                </li>
                <li>
                  <PinIcon />
                  {clinic.area}
                </li>
              </ul>
            </div>
            <img
              className="photo hero-photo"
              src={receptionPhoto}
              alt={`Reception at ${CLINIC_NAME}`}
              width="299"
              height="297"
            />
          </div>
        </section>

        <section className="section wrap" aria-labelledby="doctor">
          <h2 id="doctor">Meet your dentist</h2>
          <div className="doctor">
            <img
              className="photo doctor-photo"
              src={doctorPhoto}
              alt={`${clinic.doctor.name} at their desk`}
              width="380"
              height="475"
              loading="lazy"
            />
            <div>
              <h3>{clinic.doctor.name}</h3>
              <p className="doctor-role">{clinic.doctor.role}</p>
              <p>{clinic.doctor.background}</p>
              <figure>
                <blockquote>“{clinic.doctor.motto}”</blockquote>
                <figcaption>{clinic.doctor.approach}</figcaption>
              </figure>
              <ul className="credentials" aria-label="Qualifications and training">
                {clinic.doctor.credentials.map((credential) => (
                  <li key={credential.title}>
                    <span className="badge">{CREDENTIAL_ICONS[credential.icon]}</span>
                    <div>
                      <strong>{credential.title}</strong>
                      <span>{credential.detail}</span>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </section>

        <section className="section wrap" aria-labelledby="services">
          <h2 id="services">Our services</h2>
          {clinic.services.map((group) => (
            <article key={group.category} className="service-row">
              <h3>
                <span className="badge">{SERVICE_ICONS[group.category]}</span>
                {group.category}
              </h3>
              <ul>
                {group.items.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>
          ))}
        </section>

        <section className="section wrap" aria-labelledby="visit">
          <h2 id="visit">Visit us</h2>
          <div className="visit">
            <table>
              <caption>
                <ClockIcon />
                Opening hours
              </caption>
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
              <h3>
                <PinIcon />
                Address
              </h3>
              <p>{clinic.address}</p>
              <p className="directions">
                <a href={clinic.listingUrl} target="_blank" rel="noreferrer">
                  Get directions
                  <ArrowIcon />
                </a>
                <a href={clinic.listingUrl} target="_blank" rel="noreferrer">
                  Read patient reviews
                  <ArrowIcon />
                </a>
              </p>
              <h3>
                <PhoneIcon />
                Phone
              </h3>
              <ul>
                {clinic.phones.map((phone) => (
                  <li key={phone.number}>
                    <a href={`tel:${phone.dial}`}>{phone.number}</a>
                  </li>
                ))}
              </ul>
            </address>
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <div className="wrap">
          <p className="footer-name">
            <img src={logoMark} alt="" width="40" height="40" />
            {CLINIC_NAME}
          </p>
          <p>{clinic.address}</p>
          <p>{clinic.openDays}</p>
          <ul className="social" aria-label="Clinic on social media">
            {clinic.social.map((page) => (
              <li key={page.name}>
                <a href={page.url} target="_blank" rel="noreferrer">
                  {page.name}
                </a>
              </li>
            ))}
          </ul>
        </div>
      </footer>

      {!chatOpen && <FloatingWhatsAppButton ref={floating} onOpen={() => open(false)} />}
    </div>
  );
}
