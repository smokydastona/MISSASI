import type { ReactElement } from "react";
import { dispatch, useSimulationState } from "../../core/store";
import { SassyAvatar } from "../SassyAvatar";

const CONTACTS = ["Maya", "Alex", "Sassy Garage"];

export function PhoneScreen(): ReactElement {
  const state = useSimulationState();
  const call = state.phone.call;
  const contact = state.phone.contact ?? CONTACTS[0];

  return (
    <section className="phone-screen phone-experience" aria-labelledby="phone-title">
      <div className="screen-intro">
        <div><span className="device-kicker">SIMULATED BLUETOOTH</span><h3 id="phone-title">Phone</h3></div>
        <span className={`status-dot ${call === "active" ? "success" : call === "ringing" ? "warning" : ""}`}>{call === "idle" ? "Connected" : call}</span>
      </div>
      {call === "ringing" ? (
        <div className="call-hero call-ringing"><div className="contact-orb">{contact.slice(0, 1)}</div><h4>{contact}</h4><p>Incoming simulated call</p><div className="call-actions"><button onClick={() => dispatch("phone.accept")}>Answer</button><button onClick={() => dispatch("phone.end")}>Decline</button></div></div>
      ) : call === "active" ? (
        <div className="call-hero call-active"><div className="contact-orb">{contact.slice(0, 1)}</div><h4>{contact}</h4><p>Simulated call in progress</p><button onClick={() => dispatch("phone.end")}>End call</button></div>
      ) : (
        <>
          <div className="contact-list">{CONTACTS.map((item) => <button key={item} className={item === contact ? "selected" : ""} onClick={() => dispatch("phone.incoming", { contact: item })}><span className="contact-avatar">{item.slice(0, 1)}</span><span><b>{item}</b><small>Tap to simulate incoming call</small></span></button>)}</div>
          <p className="screen-note">Calls, contacts and messages are synthetic. MISSASI never opens telephony or messaging transports from this preview.</p>
        </>
      )}
      <div className="mascot-corner" aria-hidden="true">
        <SassyAvatar mood="listening" size="mini" />
      </div>
    </section>
  );
}
