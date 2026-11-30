// Runs once a day (see vercel.json "crons"). A tiny request to Supabase keeps the free project from pausing.
module.exports = async (req, res) => {
  try {
    const r = await fetch('https://pycagkaicbpstvgmqtmo.supabase.co/rest/v1/profiles?select=id&limit=1', {
      headers: { apikey: 'sb_publishable_TaGZ6ZdkHz4tGa17ZcespA_cUpB1IBJ' }
    });
    res.status(200).json({ ok: true, supabaseStatus: r.status, at: new Date().toISOString() });
  } catch (e) {
    res.status(200).json({ ok: false, error: String(e) });
  }
};
