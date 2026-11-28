-- ============================================================================
--  SEED: criteria set v2.0 — 24 sections, 187 criteria (54 mandatory)
--  Generated from criteria_corrected.json
--  Idempotent: safe to re-run. Run AFTER schema.sql.
-- ============================================================================
BEGIN;

INSERT INTO criteria_sets (id, version, effective_date, status, notes)
VALUES (gen_random_uuid(), '2.0', '2025-01-01', 'active',
        'Corrected dataset: deduped items, closed section-14 gap, bilingual OR/EN, weights added.')
ON CONFLICT (version) DO UPDATE SET status='active', notes=EXCLUDED.notes;

DO $$ DECLARE v_set uuid;
BEGIN
  SELECT id INTO v_set FROM criteria_sets WHERE version='2.0';

  -- sections --------------------------------------------------------------
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '1.1', 'Ala hoteelichaa', 'የሆቴሉ ውጪ ገጽታ', 'Hotel exterior', 1)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '1.2', 'Bifa gamoo sanaa', 'የሕንጻው አውድ ስፋት', 'Building form', 2)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '1.3', 'Kutaawwan faayidaa waliigalaa / Iddoo Uummataa', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'Public & service areas', 3)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '2', 'Loobii', 'ሎቢ', 'Lobby', 4)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '3', 'Waajjira fuulduraa ykn simannaa', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'Front office / reception', 5)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '4.1', 'Kutaa siree keessummootaa', 'የእንግዲ ክፍል መኝታ', 'Guest bedrooms', 6)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '4.2', 'Kutaa dhiqannaa', 'የመታጠቢያ ክፍል', 'Guest bathrooms', 7)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '5', 'Mana nyaataa', 'ምግብ ቤት', 'Restaurant', 8)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '6', 'Bar', 'ባር', 'Bar', 9)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '7', 'Galma dalagaa', 'ኮንፈረንስ አዳራሽ', 'Conference hall', 10)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '8', 'Kushina', 'ኩሽና', 'Kitchen & storage', 11)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '9.1', 'Mana qulqulleessuu', 'የጽዳት ክፍል', 'Cleaning service', 12)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '9.2', 'Miiccaa uffata', 'የትራስ ማጠቢያ', 'Laundry', 13)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '9.3', 'Kutaa Suphaa', 'የጽዳት ክፍል', 'Cleaning section', 14)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '10', 'Kuusaa', 'መከታ ክፍል', 'Storage', 15)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '11', 'Kutaa dhiqannaa ummataa', 'የህዝብ መታጠቢያ ክፍል', 'Public toilets', 16)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '12', 'Qulqullina', 'ንፁህነት', 'Hygiene', 17)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '13', 'Nageenyaa fi Nageenyaa', 'ደህንነት', 'Safety & security', 18)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '14', 'Sirna ibiddaa fi ittisa ibiddaa', 'የእሳት ስርዓትና መከላከያ', 'Fire safety system', 19)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '15', 'Tajaajila gargaarsaa', 'ተጨማሪ አገልግሎቶች', 'Additional services', 20)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '16', 'Dandeettii hojjettootaa', 'የሰራተኞች ብቃት', 'Staff competence', 21)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '17', 'Tajaajila hojjettootaa', 'የሰራተኞች አገልግሎት', 'Staff services', 22)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '18', 'Odeeffannoo mirgaa fi dirqama hojjettootaa', 'የሰራተኞች መብትና ግዴታ መረጃ', 'Employee rights & information', 23)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;
  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)
  VALUES (gen_random_uuid(), v_set, '19', 'Sirna to''annoo qulqullinaa tajaajilaa', 'የአገልግሎት ጥራት ቁጥጥር ስርዓት', 'Service quality-control system', 24)
  ON CONFLICT (criteria_set_id, code) DO NOTHING;

  -- criteria --------------------------------------------------------------
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 1, 1,
         'Hoteelli kun karaa seensaa keessummoonni salphaatti itti argatan, mallattoo kallattii fi maqaan hoteelichaa ifatti mul''ata.', 'የሆቴሉ ውጪ ገጽታ', 'The hotel is easily accessible to guests at the entrance, with clear directional signage and the hotel name visibly displayed.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 2, 2,
         'Qabeenyi, bareedinni fi ilaalchi mooraa hoteelichaa nageenya, mijataa fi tajaajila keessummootaaf akka gaariitti ilaalama.', 'የሆቴሉ ውጪ ገጽታ', 'The hotel grounds, landscaping and upkeep are well maintained for guest safety, comfort and service.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 3, 3,
         'Hoteelli kun seensaa fi ba''iinsa guddaa keessummoota qofaaf, seensaa fi ba''iinsa addaa hojjettootaa fi dhiyeessii qaba.', 'የሆቴሉ ውጪ ገጽታ', 'The hotel has a main guest entrance/exit and separate entrances for staff and deliveries.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 4, 4,
         'Gamoon kun itti fayyadama hoteelaaf kan qophaa''edha.', 'የሆቴሉ ውጪ ገጽታ', 'The building is dedicated to hotel use.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 5, 5,
         'Haala gahaa ta''een kan ijaarame, kunuunfamee fi dallaa kan qabuu fi bakka konkolaataa dhaabuu gahaa ta''een nageenya sa''aatii 24f akka bal''inaafi sadarkaa tajaajila hoteeliitti.', 'የሆቴሉ ውጪ ገጽታ', 'Adequately constructed and maintained, with a perimeter wall and sufficient parking, with 24-hour security proportional to the hotel''s size and service level.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 6, 6,
         'Bakki seensaa fi ba''uu keessummoota seenanii fi ba''aniif mijataa fi warra fedhii addaa qabaniif mijataa dha.', 'የሆቴሉ ውጪ ገጽታ', 'The entrance/exit is suitable for arriving and departing guests, including those with special needs.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 7, 1,
         'Ijaarsi gamoo akkaataa dambii gamootiin ta''uu isaa qaama dhimmi ilaallatu irraa ragaa.', 'የሕንጻው አውድ ስፋት', 'Proof from the relevant authority that the building construction complies with building codes.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 8, 2,
         'Dizaayiniin, bocni fi ijaarsi gamoo, ilaalchi, halluun isaa fudhatama qaba.', 'የሕንጻው አውድ ስፋት', 'The design, layout, construction, appearance and colour of the building are acceptable.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 9, 1,
         'Keessi, qophiin fi qulqullinni meeshaalee faayaafi faayidaa qaban sadarkaa gaarii irra jira.', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'The condition, supply and cleanliness of sanitary and utility fixtures are at a good standard.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 10, 2,
         'Lafti, foddaan, dallaan, foddaan, balbalaa fi foddaan qulqullina gaarii qaba.', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'Floors, windows, walls, doors and ceilings are in good, clean condition.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 11, 3,
         'Yoo gamoon sun darbii sadii ol (G+3) ta''e, liftii tokko kan yoo xiqqaate namoota 6 qabachuu danda''u qaba.', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'If the building is more than three storeys (G+3), it has at least one lift capable of carrying at least 6 people.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 12, 4,
         'Koridoorichi sagalee alaa gara keessaa akkasumas keessaa gara alaatti akka hin jeeqneef ijaaramuu isaa.', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'Corridors are constructed so that outside noise does not enter in and inside noise does not escape out.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 13, 5,
         'Gullalleen gara kutaa ciisichaa geessu haala gaarii irra hin jiru.', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'Staircases leading to guest rooms are in good, safe condition.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 14, 6,
         'Bakki itti bahu fi naannoon sun nageenya keessummootaaf jecha nageenya kan qabuu fi sirnaan kan kunuunfame dha.', 'የጋራ አገልግሎት ክፍሎች / የህዝብ ቦታ', 'The parking area and its surroundings are secure for guests and regularly maintained.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='1.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 15, 1,
         'Mana keessummootaa haala ammayyaatiin qindaa''e qaba.', 'ሎቢ', 'The guest waiting area is arranged in a modern style.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 16, 2,
         'Teessoo mijataa; Minjaala fi televijiinii qaba.', 'ሎቢ', 'Suitable seating; has a desk and a television.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 17, 3,
         'Bakka simannaa sanatti mana dhugaatii loobii (lobby bar) jira.', 'ሎቢ', 'A lobby bar is available at the reception area.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 18, 4,
         'Giddugala daldalaa tajaajila interneetii fi barreeffamaa kennu qaba.', 'ሎቢ', 'A business centre offering internet and printing services is available.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 19, 5,
         'Lafti, dallaan fi foddaan nageenya, mijataa fi tajaajila keessummootaaf haala gaarii hin qaban, kutaan sun ifa gahaa fi qilleensa uumamaa qaba.', 'ሎቢ', 'Floors, walls and windows are clean, comfortable and well serviced; the area has adequate lighting and natural ventilation.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 20, 1,
         'Sirna reservation, reception, herregaa fi bulchiinsa odeeffannoo kompiitaraan deeggaramu, kutaa simannaa seeraa fi dambiiwwan mala bulchiinsa iddoo kutaa ciisichaa fi (Reservation) kaffaltii iftoominaa fi hojimaata seeraa hordofuun agarsiisan qabu.', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'A computerised reservation, reception, billing and information-management system, with the reception area complying with laws and regulations on accommodation and billing transparency.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 21, 2,
         'Sirna iftoomina qabu komii fi yaada keessummootaa (Guest Relation service).', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'A transparent system for guest complaints and feedback (Guest Relation service).',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 22, 3,
         'Qabeenya imaanaa keessummootaa fi saanduqa maallaqaa nagahee waliin.', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'Secure storage for guest valuables and a safe for money.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 23, 4,
         'Kutaan simannaa sa''aatii 24 banaadha.', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'The reception desk is open 24 hours.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 24, 5,
         'Hojjettoota dandeettii fi hojimaata keessummeessitootaa sirrii ta''e hordofuun dandeettii tajaajila kennuu qaban, gad of qabuu, ilaalchaa fi gahumsa sirrii ta''e hordofuun.', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'Staff providing direct guest service follow proper conduct, courtesy and effective service standards.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 25, 6,
         'Meeshaa gargaarsa jalqabaa guutuu ta''e.', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'A complete first-aid kit is available.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 26, 7,
         'Qulqullinni tajaajila bakka simannaa gaarii ta''ee fudhatama.', 'የቀዳሚ ወይም መቀበያ ቢሮ', 'Cleanliness of reception-area service is good and acceptable.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 27, 1,
         'Sireen mijataa fi firaasha sadarkaa isaa eeggate kan barcuma mijaawaa qabu qaba.', 'የእንግዲ ክፍል መኝታ', 'Beds are suitable with mattresses of the appropriate standard and comfortable bedding.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 28, 2,
         'Sheet guyyaa guyyaan ni jijjiirama.', 'የእንግዲ ክፍል መኝታ', 'Bed sheets are changed daily.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 29, 3,
         'Kutaawwan keessatti ibsaan gahaan haguugamee jira.', 'የእንግዲ ክፍል መኝታ', 'Rooms are adequately described/labelled.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 30, 4,
         'Tokkoon tokkoon siree ibsaa siree lamaa fi minjaala siree cinaa qaba.', 'የእንግዲ ክፍል መኝታ', 'Each bed has two pillows and a bedside table.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 31, 5,
         'Balbalaa fi siree cinaatti ibsaan ibsaa jira.', 'የእንግዲ ክፍል መኝታ', 'Labels are placed on the door and beside the bed.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 32, 6,
         'Socket elektirikii gahaadha.', 'የእንግዲ ክፍል መኝታ', 'Electrical sockets are adequate.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 33, 7,
         'Siree cinatti miila miila.', 'የእንግዲ ክፍል መኝታ', 'A footrest is provided beside the bed.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 34, 8,
         'Golee fi kaarpeeti kutaa sanaaf mijatu.', 'የእንግዲ ክፍል መኝታ', 'Curtains and carpet suited to the room.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 35, 9,
         'Balballi kutaalee sanaa keessaa hanga alaatti boolla ilaalchaa kan qabu yoo ta''u, lakkoofsi kutaa balbala alaa irratti ifatti mul''ata.', 'የእንግዲ ክፍል መኝታ', 'Room doors have a viewer, and the room number is clearly visible on the outside of the door.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 36, 10,
         'Kutaan ciisichaa tokkoon tokkoon isaa foddaa banaa qaba.', 'የእንግዲ ክፍል መኝታ', 'Each guest room has an openable window.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 37, 11,
         'Bakki kutaan balbala kutaa sanaa keessa jiru ibiddi ni miliqa. Karoora seensaa fi ba''iinsa hoteelichaa agarsiisu, akka barbaachisummaa isaatti Afaan Ingiliffaa, Amaaraa fi afaanota naannootiin barreeffame, waa''ee tartiiba keessummoonni yeroo balaan tasaa hordofuu qaban.', 'የእንግዲ ክፍል መኝታ', 'The area around the room door is fire-safe. An evacuation plan for entering and leaving the hotel, written in English, Amharic and the regional language as appropriate, showing the order guests must follow in an emergency.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 38, 12,
         'Odeeffannoo ibsa kutaalee tajaajila hoteelichaa, gatii tajaajilaa, tarree nyaataa fi dhugaatii (menu) of keessaa qabu akka barbaachisummaa isaatti afaanota naannootiin Afaan Ingiliffaa fi Amaaraatiin barreeffame.', 'የእንግዲ ክፍል መኝታ', 'An information folder describing hotel services, service prices, and food & drink menus, written in English and Amharic and the regional language as appropriate.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 39, 13,
         'Teessoo fi minjaala qulqullina gaarii qabu akka gosa kutaa fi baay''ina sireetti gahaa ta''e; kan qabu.', 'የእንግዲ ክፍል መኝታ', 'Furniture and desks of good cleanliness, adequate for the room type and number of beds.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 40, 14,
         'Minjaala uffannaa ykn uffannaa daawwitii qabu.', 'የእንግዲ ክፍል መኝታ', 'A wardrobe or dressing mirror is provided.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 41, 15,
         'Deeskii fi minjaala bunaa, bakka mi''a itti kuusan.', 'የእንግዲ ክፍል መኝታ', 'A coffee desk and table, and a place to store items.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 42, 16,
         'Mini bar kan qabu yoo ta''u, bishaan dhugaatii qaruuraa lama kan koochoo qabu dhiyeessa.', 'የእንግዲ ክፍል መኝታ', 'If a minibar is provided, it offers at least two chilled bottled drinks.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 43, 17,
         'Kaabatii keessatti ijaarame kan fannifamu, baafata fi sheelfota qabu.', 'የእንግዲ ክፍል መኝታ', 'A wardrobe built into the room, with drawers and shelves.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 44, 18,
         'Baaskitii miiccaa/baaskii balfaa.', 'የእንግዲ ክፍል መኝታ', 'A laundry basket and waste bin.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 45, 19,
         'Keessummoonni boqochuu yoo barbaadan mallattoon (Kutaa hin jeeqinaa/hin tolchine) ni jira.', 'የእንግዲ ክፍል መኝታ', 'A ''Do not disturb'' sign is available for guests who wish to rest.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 46, 20,
         'Kutaa ciisichaa fi kutaa jireenyaa keessa bilbilli jira.', 'የእንግዲ ክፍል መኝታ', 'A telephone is available in the bedroom and living area.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 47, 21,
         'Keessummaan kun kutaa keessatti tajaajila nyaataa fi dhugaatii sa''aatii 24 argachuu danda''a.', 'የእንግዲ ክፍል መኝታ', 'The guest can obtain food and drink service in the room 24 hours a day.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 48, 22,
         'TV iskiriinii diriiraa kutaa hunda keessatti chaanaalii adda addaa qabu.', 'የእንግዲ ክፍል መኝታ', 'A flat-screen TV with multiple channels in every room.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 49, 23,
         'Kutaan kun sagaleen akka hin baane ykn kutaa keessa akka hin seenne kan qophaa''edha.', 'የእንግዲ ክፍል መኝታ', 'The room is soundproofed so that noise does not leave or enter.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 50, 24,
         'Tajaajilli interneetii Wifi ni argama.', 'የእንግዲ ክፍል መኝታ', 'Wi-Fi internet service is available.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 51, 25,
         'Toora hoomaa awwaannisaa bakka barbaachisaa ta''etti sirnaan fannifame.', 'የእንግዲ ክፍል መኝታ', 'Hangers are properly provided where needed.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 52, 26,
         'Kutaan ciisichaa keessummootaa bareedaadha, foddaa, foddaa fi balbala isaa qaba; Qulqullinni meeshaalee fi qophiin kutaa sanaa nageenyaafi mijataa keessummootaaf sadarkaa gaarii irra jira.', 'የእንግዲ ክፍል መኝታ', 'Guest rooms are clean, with curtains, windows and doors; the cleanliness of fixtures and supplies is at a good, safe and appropriate standard for guests.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 53, 1,
         'Dallaa mana fincaanii, foddaa fi lafti guyyaa guyyaan ni qulqullaa''a.', 'የመታጠቢያ ክፍል', 'Bathroom walls, windows and floor are cleaned daily.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 54, 2,
         'Meeshaalee qulqullinaa qulqullina gaarii qaban kanneen akka saamunaa gahaa, waraqaa mana fincaanii, rifeesa goggogsuu, daawwitii.', 'የመታጠቢያ ክፍል', 'Adequate cleaning supplies such as soap, toilet paper, hair-dryer and towels.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 55, 3,
         'Kutaawwan ciisichaa hundi mana fincaanii fi mana fincaanii mataa isaanii qabu.', 'የመታጠቢያ ክፍል', 'All guest rooms have their own private bathroom.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 56, 4,
         'Harkaa fi fuula dhiqachuu fi teessoo mana fincaanii.', 'የመታጠቢያ ክፍል', 'Hand- and face-washing basin and a bathroom mirror.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 57, 5,
         'Yeroo kamiyyuu tajaajila bishaan ho''aa fi qabbanaawaa qaba, akkasumas shawaariin qaba.', 'የመታጠቢያ ክፍል', 'Hot and cold water is always available, and a shower is provided.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 58, 6,
         'Golee ykn balbala cufamuu fi banamuu danda''u qabaachuu.', 'የመታጠቢያ ክፍል', 'A lockable curtain or door is provided.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 59, 7,
         'Rugs fi tubs mana fincaanii kan hin siqnedha.', 'የመታጠቢያ ክፍል', 'Bathroom rugs and tubs are non-slip.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 60, 8,
         'Lafti fi dallaan isaa seraamikiidhaan kan haguugamedha.', 'የመታጠቢያ ክፍል', 'Floor and walls are tiled with ceramic.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 61, 9,
         'Balballi qulfii qabuu fi kutaa ciisichaa fi mana fincaanii adda baasu jira.', 'የመታጠቢያ ክፍል', 'A lockable door separating the bedroom and bathroom is provided.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 62, 10,
         'Lafti mana fincaanii fi lafti kutaa ciisichaa tokko.', 'የመታጠቢያ ክፍል', 'The bathroom floor and the bedroom floor are level (no step).',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 63, 11,
         'Daawwitii mudhii olitti mul''atu waliin.', 'የመታጠቢያ ክፍል', 'A towel rail/hook is mounted at an appropriate height.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 64, 12,
         'Kutaawwan qulqulluu fi haala gaariin kan kunuunfamaniidha.', 'የመታጠቢያ ክፍል', 'Bathrooms are clean and well maintained.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 65, 13,
         'Bakka haalluu itti kaa''an ykn sheelfii.', 'የመታጠቢያ ክፍል', 'A shelf or place to put clothes.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 66, 14,
         'Meeshaa uffata itti fannifamu ykn fannifamu.', 'የመታጠቢያ ክፍል', 'A drying rack or drying facility for clothes.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 67, 15,
         'Balfaa waliin.', 'የመታጠቢያ ክፍል', 'A waste bin with a lid.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 68, 16,
         'Ifa fi socket gahaan jira.', 'የመታጠቢያ ክፍል', 'Adequate lighting and sockets.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='4.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 69, 1,
         'Mana nyaataa ciree, laaqanaa fi irbaata dhiyeessuu danda''u qaba.', 'ምግብ ቤት', 'The restaurant offers crockery, cutlery and linen.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 70, 2,
         'Manni nyaataa sanatti dhihoo kan jiru, bakki dhiqannaa fi mana fincaanii dandeettii mana nyaataa sanaa wajjin walmadaalu jira.', 'ምግብ ቤት', 'A nearby hand-wash area and toilets whose capacity matches the restaurant''s seating capacity.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 71, 3,
         'Nyaataa fi dhugaatii biyya keessaa fi idil-addunyaa filannoo bal''aa dhiyeessuu kan danda''u.', 'ምግብ ቤት', 'Able to offer a wide choice of local and international food and drink.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 72, 4,
         'Menu guyyaa guyyaa qaba.', 'ምግብ ቤት', 'A daily menu is available.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 73, 5,
         'Teessoo fi minjaala qulqullina gaarii qabuu fi mijataa fi jabaa ta''een, guddinni fi bakki teessoo fi minjaalotaa bal''ina mana nyaataa wajjin walmadaala.', 'ምግብ ቤት', 'Good-quality, sturdy and suitable furniture and tables, with the size and layout matching the restaurant''s area.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 74, 6,
         'Buufata tajaajilaa gahumsa kenniinsa tajaajilaa gargaaru qaba.', 'ምግብ ቤት', 'A service station that supports service delivery.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 75, 7,
         'Nyaata qulqullina gaarii qabu kan hin cufamne. Meeshaalee dhugaatii fi tajaajilaa wajjin.', 'ምግብ ቤት', 'Quality food that does not run out, with drinks and service equipment.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 76, 8,
         'Lafti, dallaan, foddaan, balballi, foddaa fi keessa mana nyaataa nageenya, tajaajilaa fi mijataa keessummootaaf qulqullina gaarii qaba.', 'ምግብ ቤት', 'Floors, walls, windows, doors and ceiling of the restaurant are clean, safe, well-serviced and comfortable for guests.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 77, 9,
         'Keessummoota fedhii addaa qabaniif kan mijatu.', 'ምግብ ቤት', 'Suitable for guests with special dietary needs.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 78, 10,
         'Qulqullinni huccuu minjaalaa fi meeshaaleen biroo sadarkaa gaarii irra jira.', 'ምግብ ቤት', 'Cleanliness of table linen and other equipment is at a good standard.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 79, 11,
         'Hojjettoota gahumsa ogummaa qaban, gahumsa qabaniifi amala gaarii qaban sirna dhiheessi nyaataa fi dhugaatii sirrii ta''e hordofuun keessummeessuu danda''an.', 'ምግብ ቤት', 'Trained, competent and well-conducted staff able to serve food and drink following proper service standards.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 80, 12,
         'Meeshaalee qulqullina olaanaa qaban kanneen akka bakka dhugaatii fi firijii, maashinii bunaa, kaawuntarii mana dhugaatii, sinqii, fi bakka keessummeessitootaa kan qabudha.', 'ምግብ ቤት', 'High-cleanliness equipment such as drinks and fridge area, coffee machine, drinks counter, sink and serving area.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 81, 13,
         'Dhiyeessii nyaataa fi dhugaatii mana nyaataa kanaa fi keessummeessitoonni qulqullina gaarii qabu.', 'ምግብ ቤት', 'The restaurant''s food and drink servers have good cleanliness.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 82, 14,
         'Qilleensa qulqulluu uumamaa seenuu kan danda''u.', 'ምግብ ቤት', 'Natural clean air can enter.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='5'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 83, 1,
         'Haala gaariin ijaaramee fi haala gaariin qindaa''ee fi dhugaatii alkoolii fi alkoolii hin qabne qulqullina gaarii qabu.', 'ባር', 'Well-built and well-arranged, serving alcoholic and non-alcoholic drinks of good quality.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 84, 2,
         'Nyaataa fi dhugaatii salphaa biyya keessaa fi biyya alaa ni dhiheessa.', 'ባር', 'Serves light local and international food and drinks.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 85, 3,
         'Menuu tarree dhugaatii agarsiisu qaba.', 'ባር', 'A menu showing the drinks list.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 86, 4,
         'Kan tajaajila barbaadamuuf mijatuu fi sirnaan kunuunfaman.', 'ባር', 'Suitable for the required service and regularly maintained.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 87, 5,
         'Sheelfiin meeshaalee irraa hojjetame jira.', 'ባር', 'Shelving made of suitable material is provided.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 88, 6,
         'Firijii qulqullina olaanaa qabu, maashinii bunaa, kaawuntarii mana dhugaatii, meeshaa mi''a dhiqachuu.', 'ባር', 'High-cleanliness fridge, coffee machine, drinks counter and washing equipment.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 89, 7,
         'Fi mijaa''ina.', 'ባር', 'Comfortable and suitable.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 90, 8,
         'Minjaala mijataa fi qulqullina olaanaa qabu.', 'ባር', 'Suitable tables of high cleanliness.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 91, 9,
         'Lafti, dallaan, foddaan, foddaa fi balballi mana dhugaatii nageenya, mijataa fi tajaajila keessummootaaf haala gaarii irra jira.', 'ባር', 'Floors, walls, windows, ceiling and doors of the bar are clean, safe and well-serviced for guests.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='6'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 92, 1,
         'Galma tajaajila hoteelichaa wajjin wal madaalu fi guddaa ta''ee fi walgahiidhaaf tajaajila kaayyoo hedduu kennuu danda''u.', 'ኮንፈረንስ አዳራሽ', 'A hall proportional to the hotel''s services, large, and able to provide multi-purpose service for meetings.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='7'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 93, 2,
         'Lafti fi dallaan isaas injinariingiidhaan kan hojjetamedha.', 'ኮንፈረንስ አዳራሽ', 'Its floor and walls are engineered.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='7'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 94, 3,
         'Teessoowwanii fi minjaala mijataa galmichaan walsimu.', 'ኮንፈረንስ አዳራሽ', 'Its seating and tables are suitable and match the hall.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='7'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 95, 4,
         'Mana fincaanii dhiiraa fi dubartootaa kan baay''ina namoota galmi sun keessummeessuu wajjin walmadaalu.', 'ኮንፈረንስ አዳራሽ', 'Male and female toilets whose capacity matches the number of people the hall can host.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='7'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 96, 1,
         'Kutaa nyaata itti bilcheessan guddaa qaba.', 'ኩሽና', 'A large food-preparation area.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 97, 2,
         'Qulqullinni kutaa sanaa gaarii dha, iddoo ibiddaa gaazii fi elektirikii, firijii adda addaa gosa nyaataa adda addaatiif, fi firijii ykn sinqii kutaa qorraa keessa deemuu.', 'ኩሽና', 'Good cleanliness of the area, with gas and electrical fire points, separate fridges for different food types, and a fridge or cold-room.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 98, 3,
         'Liftii addaa irratti kan argamu qabu yoo ta''e.', 'ኩሽና', 'A dedicated service lift where required.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 99, 4,
         'Balbala keessoo meeshaalee jallisii itti fudhatan, balfa itti gatuuf, akkasumas hojjettoota seensaa fi ba''an qaba.', 'ኩሽና', 'An internal door for receiving goods, for disposing of refuse, and for staff entry and exit.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 100, 5,
         'Bakka bakka gahaa qabu, guddina tajaajila hoteelichaa, sadarkaa fi baay''ina kutaalee nyaataa irratti hundaa''uun, meeshaalee fi meeshaalee nyaata qopheessuuf itti kuufamuu fi hojjettoonni salphaatti akka socho''an kan taasisu.', 'ኩሽና', 'Adequate storage, proportional to the hotel''s size and number of food sections, where food-preparation equipment is stored and staff can move easily.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 101, 6,
         'Firijii, sheelfota fi baafata nyaata itti kuusan adda addaa qaba.', 'ኩሽና', 'Separate fridges, shelves and food-storage racks.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 102, 7,
         'Kutaa miiccaa meeshaalee gahaa qabu.', 'ኩሽና', 'A dish-washing area with adequate equipment.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 103, 8,
         'Kutaan sun qilleensaa fi ifa gahaa akka seenu foddaa qaba.', 'ኩሽና', 'The area has windows for adequate ventilation and light.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 104, 9,
         'Bakka balfi itti gatamu sirnaan haguugame qaba.', 'ኩሽና', 'A properly covered refuse-disposal area.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 105, 10,
         'Qabiyyee tajaajila hoteelichaa, guddinaa fi sadarkaa isaa irratti hundaa''uun dhiyeessii bishaanii, ibsaa fi gaazii amanamaa qaba.', 'ኩሽና', 'Reliable water, electricity and gas supply proportional to the hotel''s capacity and size.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 106, 11,
         'Dallaan isaa seraamikii adiin kan haguugame yoo ta''u, lafti kan dhiqamuu fi kan hin siqne yoo ta''u, yeroo hunda qulqulluu ta''ee kan eegamudha.', 'ኩሽና', 'Walls covered with white ceramic tile, washable non-slip floor, kept clean at all times.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 107, 12,
         'Bishaan ho''aa fi qabbanaawaa fi saamunaadhaan harka dhiqachuu.', 'ኩሽና', 'Hot and cold water with soap for hand-washing.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 108, 13,
         'Meeshaalee ibidda dhaamsuu gahaa fi gargaarsa jalqabaa guutuu. Sanduuqa gargaarsa yaalaa qaba.', 'ኩሽና', 'Adequate fire-fighting equipment and a complete first-aid kit, including a medical-aid box.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 109, 14,
         'Qulqullinni nyaataa fi dhiheessichaa akka gaariitti ilaalama.', 'ኩሽና', 'Cleanliness of food and its presentation is properly inspected.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='8'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 110, 1,
         'Qulqullina kutaalee hoteelichaa adda addaa.', 'የጽዳት ክፍል', 'Cleanliness of the various hotel areas.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 111, 2,
         'Meeshaalee keessummootaa kan badan ykn dagataman kan itti kuusan/bakka kuusaa ni jira.', 'የጽዳት ክፍል', 'A lost-and-found storage for guest items that are missing or forgotten.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 112, 3,
         'Meeshaa gargaarsa jalqabaa guutuu.', 'የጽዳት ክፍል', 'A complete first-aid kit.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 113, 4,
         'Meeshaalee ibidda dhaamsuu.', 'የጽዳት ክፍል', 'Fire-fighting equipment.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 114, 5,
         'Maanu''alii adeemsa mana qulqulleessuu kan adeemsa qulqulleessuu fi qophii hojii mana qulqulleessuu hoteelichaa ibsu.', 'የጽዳት ክፍል', 'A cleaning-procedure manual describing the cleaning process and the hotel''s cleaning-work preparation.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 115, 6,
         'Qulqullina kutaalee keessummootaa, wiirtuuwwan gurgurtaa fi bakka waliinii.', 'የጽዳት ክፍል', 'Cleanliness of guest rooms, sales points and common areas.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.1'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 116, 1,
         'Miiccaa of danda''ee kan meeshaalee ammayyaa miiccaa, gogsuu fi sibiilaa qabu.', 'የትራስ ማጠቢያ', 'An in-house laundry with modern washing, drying and ironing equipment.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 117, 2,
         'Kutaa Quncee talbaa kan sheelfota gahaa, bakka uffata itti fannifamu, maashinii huccuu hojjechuu qindeessu.', 'የትራስ ማጠቢያ', 'A linen room with adequate shelves, a place to iron clothes, and an ironing machine.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 118, 3,
         'Tajaajila qulqullina goggogaa hoteelichi kennu.', 'የትራስ ማጠቢያ', 'A dry-cleaning service offered by the hotel.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.2'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 119, 1,
         'Maanuwaalii suphaa qabaachuu.', 'የጽዳት ክፍል', 'A cleaning manual is held.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 120, 2,
         'Sagantaa suphaa meeshaalee kutaalee adda addaa keessatti qabaachuu.', 'የጽዳት ክፍል', 'A cleaning schedule for the equipment in each area.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 121, 3,
         'Yeroo hunda sakatta''amuu fi suphamuu isaanii.', 'የጽዳት ክፍል', 'They are always inspected and cleaned.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 122, 4,
         'Namoota hojii kana irratti bobba''aniif uffata nageenyaa qabaachuun nageenya isaanii eeguun barbaachisaa dha.', 'የጽዳት ክፍል', 'It is essential that staff working in this area wear safety clothing to protect their safety.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='9.3'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 123, 1,
         'Manni kuusaa sirnaan qindaa''ee jira.', 'መከታ ክፍል', 'The storage room is orderly and well arranged.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='10'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 124, 2,
         'Manni kuusaa ifa gahaa seenuu danda''a.', 'መከታ ክፍል', 'Adequate light enters the storage room.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='10'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 125, 3,
         'Meeshaa ibidda dhaamsu.', 'መከታ ክፍል', 'Fire-fighting equipment.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='10'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 126, 4,
         'Keessi mana kuusaa, lafti, dallaa fi foddaan isaa sirnaan kan ijaarame yoo ta''u; Sirnaan qindaa''ee fi sirna bulchiinsa qabeenyaa sirrii ta''e hordofuu.', 'መከታ ክፍል', 'The storage room''s interior, floor, walls and windows are properly constructed; orderly and following a proper property-management system.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='10'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 127, 1,
         'Kutaa keessummootaa fi naannoo galma kaayyoo hedduu qabu keessatti bishaan ho''aa fi qabbanaawaa adda ta''e dhiiraa fi dubartootaaf gahaa ta''e (mana fincaanii dhiiraa fi dubaraa baay''inaan gahaa ta''e).', 'የህዝብ መታጠቢያ ክፍል', 'Adequate separate hot and cold water for men and women in guest areas and multi-purpose halls (sufficient male and female toilets).',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 128, 2,
         'Manni fincaanii kun keessummoota fedhii addaa qabaniif mijataa dha.', 'የህዝብ መታጠቢያ ክፍል', 'The toilets are suitable for guests with special needs.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 129, 3,
         'Kootii nan fannisa.', 'የህዝብ መታጠቢያ ክፍል', 'A coat hook is provided.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 130, 4,
         'Goggogduu harkaa elektirikii, haalluu waraqaa yeroo tokkotti gatamu, waraqaa mana fincaanii haalluu sterilize qabu.', 'የህዝብ መታጠቢያ ክፍል', 'Electric hand-dryer, single-use paper towels, and sterilised toilet-paper holders.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 131, 5,
         'Saamunaa dhangala''aa, haalluu, daawwitii fi balfa qaba.', 'የህዝብ መታጠቢያ ክፍል', 'Liquid soap, towels, mirror and a waste bin.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 132, 6,
         'Dallaa, sillaasee fi lafti kutaalee, ilaalchi isaanii akka waliigalaatti nageenya, tajaajilaa fi mijataa keessummootaaf sadarkaa gaarii irra jira.', 'የህዝብ መታጠቢያ ክፍል', 'Walls, ceiling and floors of these areas are overall safe, well-serviced and at a good standard for guests.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 133, 7,
         'Qilleensa qulqulluu.', 'የህዝብ መታጠቢያ ክፍል', 'Clean air / ventilation.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='11'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 134, 1,
         'Hojjettoonni hoteelichaa keessummaa waliin kallattiin qunnamtii qaban ragaa qorannoo fayyaa dhaabbata dhimmi ilaallatu irraa kan qaban yoo ta''u kunis ji''a 6tti haaromfama.', 'ንፁህነት', 'Staff in direct contact with guests hold a health-research certificate from the relevant authority, renewed every 6 months.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='12'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 135, 2,
         'Tubooleen bishaan ba''u mijatoo ta''an bishaan ba''u sarara guddaa waliin walqunnamsiisu ykn kuufamni bishaanii mijaawaa ta''e isaaf ijaarama.', 'ንፁህነት', 'Waste-water pipes are suitable and connected to the main sewer line, or a proper septic tank is built.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='12'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 136, 3,
         'Bakka qorichi ilbiisotaa fi farra aramaa yeroo hunda itti biifamu.', 'ንፁህነት', 'Pest-control (insecticide and rodenticide) bait stations are always placed.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='12'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 137, 4,
         'Sirna kuusaa fi gatuu balfaa sirnaan kunuunfame qaba.', 'ንፁህነት', 'A properly maintained waste-storage and disposal system.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='12'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 138, 5,
         'Tajaajila qulqullina bishaanii kennuu.', 'ንፁህነት', 'A water-treatment / clean-water service is provided.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='12'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 139, 1,
         'Tokkoon tokkoon kutaa tajaajilaa keessatti meeshaalee ibidda dhaamsuu gosa adda addaa gahaa fi sirnaan kunuunfame.', 'ደህንነት', 'Adequate and well-maintained fire-fighting equipment of various types in every service area.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 140, 2,
         'Tokkoon tokkoon kutaa tajaajilaa keessatti bilbilli hatattamaa ni jira.', 'ደህንነት', 'An emergency telephone in every service area.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 141, 3,
         'Gamoon sun dabaree lamaa ol yoo qabaate, sadarkaa hatattamaa ykn miliquu qaba.', 'ደህንነት', 'If the building has more than one storey, it has an emergency exit / staircase.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 142, 4,
         'Tajaajila nageenyaa qindaa''aa sa''aatii 24 kan qabu yoo ta''u, naannoo hoteelichaa hundatti akka seenan kan taasisudha.', 'ደህንነት', 'Coordinated 24-hour security service covering the entire hotel premises.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 143, 5,
         'Meeshaalee mi''a sakatta''uu fi karaa kompiitaraan gargaaraman qaba.', 'ደህንነት', 'Computerised item-checking equipment is available.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 144, 6,
         'Hojjettoonni hoteelichaa itti fayyadama meeshaalee ittisa ibiddaa fi tarkaanfiiwwan gargaarsa jalqabaa yeroo balaa tasaa fudhatamuu qaban irratti leenjii kan fudhatan ta''u ibsameera.', 'ደህንነት', 'Hotel staff are trained in the use of fire-extinguishing equipment and first-aid measures to be taken in an emergency.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 145, 7,
         'Kaameeraa nageenya ammayyaa / Kaameeraa Hordoffii Nageenyaa guutummaatti qindaa''e.', 'ደህንነት', 'Modern security cameras / a fully integrated surveillance system.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 146, 8,
         'Tokkoon tokkoon lafaa reelii hoosii ibiddaa qaba.', 'ደህንነት', 'A fire-hose reel on every floor.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 147, 9,
         'Balbaloonni fi kaarpeetonni kutaa ciisichaa fi wiirtuuwwan tajaajila waliigalaa keessatti argaman yeroo murtaa''eef ibidda kan hin dandeenyedha.', 'ደህንነት', 'Doors and carpets in guest rooms and common service areas are fire-resistant for a specified period.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 148, 10,
         'Kilinika gargaarsa yaalaa waliigalaa guutuu fi ogeessa fayyaa waamicha irratti argamu.', 'ደህንነት', 'A complete first-aid clinic and a medical professional on call.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 149, 11,
         'Keessummoonni hoteelichaa tajaajila dhaabbatichaa fayyadamaa osoo jiranii balaan yoo mudate miidhaa fi ibiddi akka isaan mudatu inshuraansii ni qabaatu.', 'ደህንነት', 'Insurance covering guests for injury and fire while using the establishment''s services.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 150, 12,
         'Hojjettoonni nageenyaa amala gaarii qabaniifi sirna nageenyaa sirrii ta''e hordofanii fi gahumsaa fi gahumsa qaban gahaadha.', 'ደህንነት', 'Security staff are of good conduct, follow proper security procedures, and are adequately trained and competent.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='13'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 151, 1,
         'Sirna osoo ibiddi uumame of isaanii dha''anitti addaan bittinnee dhoobessa ibiddaa (smoke detector) hunda kutaa tajaajilaa fi ciisichaa keessatti qaba.', 'የእሳት ስርዓትና መከላከያ', 'An automatic fire-detection system with smoke detectors in all service and guest areas.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='14'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 152, 2,
         'Sirni dhoobessa ibiddaa ka''uu ijaarsa hunda irratti dhukaasa bishaan ykn gaazii sirnaan dabarsu qaba.', 'የእሳት ስርዓትና መከላከያ', 'The fire-alarm system triggers a sprinkler or gas-suppression system across the building.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='14'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 153, 3,
         'Tarkaanfii safuu fi ittisaa ibiddaa (Fire Safety Plan) barreeffamee hojjettootaf beeksisaa ta''e qabu.', 'የእሳት ስርዓትና መከላከያ', 'A written Fire Safety Plan communicated to all staff.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='14'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 154, 4,
         'Qabiyyee ibidda dhaamsuu (baaldariin, extinguiser) waliigalaa fi lakkoofsa isaa akka barbaachisummaa kutaaatti qindeessitame qaba.', 'የእሳት ስርዓትና መከላከያ', 'Fire-fighting equipment (blankets, extinguishers) in number and type appropriate to each area.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='14'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 155, 5,
         'Iddoon walitti qabamus ibiddaa (assembly point) adda baasuu fi mallattoon isaa ifatti agarsiifame qaba.', 'የእሳት ስርዓትና መከላከያ', 'A designated fire assembly point, clearly signposted.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='14'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 156, 6,
         'Qophiin fi sagantaan boocha ibiddaa (fire drill) waggaatti guyyoota 2 hojjetamee galmeessifama.', 'የእሳት ስርዓትና መከላከያ', 'A fire drill is conducted and documented at least twice a year.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='14'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 157, 1,
         'Tokkoon tokkoon hoteelaa yoo humni ibsaa addaan cite humni akka kennu jenereetarii sadarkaa isaa eeggate qaba.', 'ተጨማሪ አገልግሎቶች', 'Each hotel has a standby generator sized to its level if mains power is interrupted.',
         false, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 158, 2,
         'Oomishaalee keessummootaa qulqullina olaanaa qaban adda addaa kanneen akka soofaa, DVD, kitaabota, barruulee, gaazexaa, minjaala dachaafamuu danda''u, meeshaalee suphaa, kophee qulqulleessan, karameellaa, chokoleetii, kukii fi crackers dabalatee dhiyeessuu.', 'ተጨማሪ አገልግሎቶች', 'A range of high-quality guest amenities such as soap, DVD, books, magazines, newspapers, extra pillows, cleaning items, shoe-cleaner, sweets, chocolate, cookies and crackers.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 159, 3,
         'Odeeffannoon turistiidhaaf barbaachisu hundi kitaabota, birooshura fi meeshaalee elektirooniksii odeeffannoo dabarsan biroo akkasumas kutaa ciisichaa keessummootaa, kutaa boqonnaa, kutaa boqonnaa fi bakka simannaa keessatti argamu qaba.', 'ተጨማሪ አገልግሎቶች', 'All tourist-relevant information - books, brochures and electronic information media - is available in guest rooms, rest areas, and the reception.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 160, 4,
         'Taankii kuusaa bishaanii qulqulluu fi gahaa ta''ee fi yoo hanqinni bishaanii yoo mudate yoo xiqqaate guyyoota shan dhiyeessii kennuu danda''u qaba.', 'ተጨማሪ አገልግሎቶች', 'A clean, adequate water-storage tank that can supply at least five days of water if a shortage occurs.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 161, 5,
         'Sirna qabeenya keessummootaa bade fi dagatame kuusuu fi qabachuu.', 'ተጨማሪ አገልግሎቶች', 'A system for storing and holding lost or forgotten guest property.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 162, 6,
         'Yoo xiqqaate wiilcheeriin tokko kan bakka namoonni baay''inaan argamanitti muuziqaa mi''aa mijaawaa ta''eef gaaffii irratti kennamuu danda''u.', 'ተጨማሪ አገልግሎቶች', 'At least one wheelchair available on request for places where many people gather.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 163, 7,
         'Tajaajila saawunaa, jiminaaziyeemii, danfaa dhiqannaa fi masaajii, dhiiraa fi dubartootaaf adda.', 'ተጨማሪ አገልግሎቶች', 'Sauna, gym, steam-bath and massage services, separate for men and women.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 164, 8,
         'Siree fi firaasha gahaa qaba.', 'ተጨማሪ አገልግሎቶች', 'Adequate beds and bedding (for extra guests).',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 165, 9,
         'Bakka tamboo xuuxuu fi hin xuuxne murtaa''e ifatti agarsiisuu.', 'ተጨማሪ አገልግሎቶች', 'Designated smoking and non-smoking areas are clearly indicated.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 166, 10,
         'Bakki tapha ijoollee ni jira.', 'ተጨማሪ አገልግሎቶች', 'A children''s play area is available.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 167, 11,
         'Tajaajila adda addaa kan akka saaloonii miidhaginaa, mana miidhaginaa, mana daraaraa, mana keekii fi daabboo, akkasumas manneen daldalaa adda addaa qaba.', 'ተጨማሪ አገልግሎቶች', 'Various services such as a beauty salon, barber, florist, cake/bakery and various shops.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 168, 12,
         'Taateewwan addaa guyyaa hoteelicha keessatti gaggeeffaman; Barreeffamoonni odeeffannoo waa''ee tajaajila kutaa gurgurtaa agarsiisan jiru.', 'ተጨማሪ አገልግሎቶች', 'Special events held at the hotel; information materials describing the services of the sales areas are available.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 169, 13,
         'Tajaajila baankii hoteelichi kennu.', 'ተጨማሪ አገልግሎቶች', 'Banking service offered by the hotel.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 170, 14,
         'Hoteela buufata xiyyaaraa, buufata xiyyaaraa hoteelaa tajaajila geejibaa bilisaa / kennuu kan danda''u.', 'ተጨማሪ አገልግሎቶች', 'Hotel airport shuttle service, free or paid.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 171, 15,
         'Taaksii argachuun ykn bilbiluun mijataa dha.', 'ተጨማሪ አገልግሎቶች', 'Obtaining or calling a taxi is convenient.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='15'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 172, 1,
         'Hojjettoonni ogummaadhaan leenji''an, hojii sanaaf mijatan, sirna dhiheessi nyaataa fi dhugaatii sirrii ta''e hordofanii fi gahumsa, gad of deebisuu, ilaalchaa fi gahumsa barbaachisu, akkasumas amala gaarii qaban gahaadha.', 'የሰራተኞች ብቃት', 'Staff are professionally trained, suited to their role, follow proper food and drink service standards, and meet the requirements of competence, self-discipline, courtesy and efficiency, with good conduct.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='16'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 173, 2,
         'Hojjettoota hoteelaa hunda keessaa yoo xiqqaate %90 damee hojii isaanii irratti leenji''aniiru.', 'የሰራተኞች ብቃት', 'At least 90% of all hotel staff are trained in their field.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='16'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 174, 3,
         'Hogganaa Hoteelaa yoo xiqqaate digrii Manaajimantii Hoteelaa dhaabbata leenjii beekamtii qabu irraa fi muuxannoo hojii waggaa 5 kan qabu.', 'የሰራተኞች ብቃት', 'The Hotel Manager holds at least a degree in Hotel Management from a recognised training institution and has at least 5 years of experience.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='16'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 175, 1,
         'Hojjettoonni hundi yeroo hunda qophii dhuunfaa isaanii eeguu qabu.', 'የሰራተኞች አገልግሎት', 'All staff must maintain personal grooming at all times.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 176, 2,
         'Hojjettoonni tajaajila hoteelichaa uffata qulqullina qabu ni dhiyeessu.', 'የሰራተኞች አገልግሎት', 'Staff serving the hotel wear clean uniforms.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 177, 3,
         'Hojjettoonni eenyummaa isaanii ibsu garaa isaanii irratti waraqaa eenyummaa / baajii / qabu.', 'የሰራተኞች አገልግሎት', 'Staff wear an ID badge / pin showing their identity.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 178, 4,
         'Hojjettoota hoteelichaa uffata uffatan tokkoon tokkoon isaaniif locker tokko.', 'የሰራተኞች አገልግሎት', 'Each uniformed staff member has an individual locker.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 179, 5,
         'Kutaan jijjiirraa dhiiraa fi dubartootaaf adda ta''e jira.', 'የሰራተኞች አገልግሎት', 'Separate male and female changing rooms.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 180, 6,
         'Hojjettoota dhiiraa fi dubaraaf bishaan ho''aa fi qabbanaawaa addaan baasuu, shawaariin, harka dhiqannaa fi daawwitii mana fincaanii waraqaa mana fincaanii, saamunaa fi haalluu.', 'የሰራተኞች አገልግሎት', 'Separate hot and cold water for male and female staff, with shower, hand-wash, toilet paper, soap and towels.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 181, 7,
         'Sadarkaa tajaajilaa fi baay''ina hojjettootaa irratti hundaa''uun hoteelichi konkolaataa geejjibaa hojjettootaaf ta''u qaba.', 'የሰራተኞች አገልግሎት', 'The hotel provides staff transport proportional to the service level and number of staff.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 182, 8,
         'Manni nyaataa hojjettootaa haala gaariin kunuunfame, ijaaramee fi qindaa''ee fi yeroo tokkotti hojjettoota hojiirra jiran keessaa %50 keessummeessuu danda''u qaba.', 'የሰራተኞች አገልግሎት', 'A staff canteen, well-maintained and arranged, able to serve at least 50% of on-duty staff at a time.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='17'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 183, 1,
         'Odeeffannoo (Employee hand book) hojjettoonni hoteelichaa mirgaa fi dirqama isaanii kan beekan, naamusaa fi seera hoggansa ogummaan barbaadu qaba.', 'የሰራተኞች መብትና ግዴታ መረጃ', 'An Employee Handbook informing hotel staff of their rights and duties, the code of conduct and the rules of professional management.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='18'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 184, 2,
         'Sirna HR iftoomina qabu kan qacarrii, misooma, jijjiirraa, leenjii, hojii dhaabuu fi kkf. Maanuwaalii bulchiinsaa qaba.', 'የሰራተኞች መብትና ግዴታ መረጃ', 'A transparent HR system covering discipline, development, transfer, training, termination etc., with an administrative manual.',
         true, 2, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='18'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 185, 1,
         'Sirna to''annoo/sakatta''iinsa qulqullinaa sirnaan kan qindaa''e yoo ta''u, galmee fi sagantaan isaa barreeffamee hojjettootaaf beekkamtuu ta''e qaba.', 'የአገልግሎት ጥራት ቁጥጥር ስርዓት', 'A formal, integrated quality-assurance / monitoring system, with a written document and schedule communicated to staff.',
         true, 3, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='19'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 186, 2,
         'Galmee yaada keessummootaa (Guest feedback) kuusuu fi xiyyeeffannoo guddisuuf itti fayyadama.', 'የአገልግሎት ጥራት ቁጥጥር ስርዓት', 'A guest-feedback record is collected and used for improvement.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='19'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;
  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)
  SELECT gen_random_uuid(), v_set, s.id, 187, 3,
         'Morkataa (auditor) keessoo ykn alaa waggaa tokkootti qulqullina hoteelichaa sakatta''a.', 'የአገልግሎት ጥራት ቁጥጥር ስርዓት', 'An internal or external auditor reviews hotel quality once a year.',
         false, 1, 'yes_no'
  FROM sections s WHERE s.criteria_set_id=v_set AND s.code='19'
  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;

  -- star thresholds -------------------------------------------------------
  INSERT INTO star_thresholds (id, criteria_set_id, star_level, min_score, requires_all_mandatory)
  VALUES (gen_random_uuid(), v_set, 1, 60.00, true)
  ON CONFLICT (criteria_set_id, star_level) DO NOTHING;
  INSERT INTO star_thresholds (id, criteria_set_id, star_level, min_score, requires_all_mandatory)
  VALUES (gen_random_uuid(), v_set, 2, 75.00, true)
  ON CONFLICT (criteria_set_id, star_level) DO NOTHING;

END $$;

-- demo admin user (change password_hash in production)
INSERT INTO users (id, email, full_name, role, region, is_active, password_hash)
VALUES (gen_random_uuid(), 'admin@tourism.gov.et', 'System Administrator', 'admin', 'Addis Ababa', true,
        'REPLACE_WITH_BCRYPT_HASH')
ON CONFLICT (email) DO NOTHING;

-- demo inspector
INSERT INTO users (id, email, full_name, role, region, is_active, password_hash)
VALUES (gen_random_uuid(), 'inspector@tourism.gov.et', 'Demo Inspector', 'inspector', 'Oromia', true,
        'REPLACE_WITH_BCRYPT_HASH')
ON CONFLICT (email) DO NOTHING;

-- demo hotel
INSERT INTO hotels (id, name, owner_name, star_applied, city, region, year_started, status)
VALUES (gen_random_uuid(), 'Demo Lake View Hotel', 'Demo Owner PLC', 1, 'Hawassa', 'Sidama', 2020, 'active')
ON CONFLICT (license_no) DO NOTHING;

COMMIT;

-- verify
SELECT 'criteria_sets' t, count(*) n FROM criteria_sets
UNION ALL SELECT 'sections', count(*) FROM sections
UNION ALL SELECT 'criteria', count(*) FROM criteria
UNION ALL SELECT 'star_thresholds', count(*) FROM star_thresholds;
