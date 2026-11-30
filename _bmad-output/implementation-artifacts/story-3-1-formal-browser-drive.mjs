// W01 route/DOM adapter. Only login and logout are submitted.
async function drive() {
    const plan = readJson(opts.inspection);
    const sample = plan.samples.story31_devices;
    const ids = [...new Set([sample?.populated, sample?.empty].filter(Boolean))];
    if (!ids.length || ids.some(x => !/^[1-9][0-9]*$/.test(x)) ||
        plan.desired_port !== Number(origin.port) || plan.acl_result !== "EXACT_COLUMNS_PRESENT" ||
        Date.now() >= Date.parse(plan.samples.safe_until)) throw Error("No qualified device routes.");
    const detail = "/equipment/" + ids[0] + "/", confirm = detail + "status/", history = detail + "history/";
    // Like the proven link/form actions, return the CDP evaluation before
    // navigating. The surrounding action still requires the real document.
    async function adminNav(path) {
        const url = new URL(path, origin).href;
        if (!await evaluate(`(() => { setTimeout(()=>location.assign(${JSON.stringify(url)}),0); return true; })()`))
            throw Error("Could not schedule approved administrator navigation.");
    }
    if (opts.role === "anonymous") {
        for (const path of [confirm, history]) {
            await action(() => nav(path), path, 302, "GET", "/login/");
            const hits = documentReceipts.filter(x => x.method === "GET" && x.path === path && x.status === 302);
            if (hits.length !== 1 || hits[0].redirect?.path !== "/login/" ||
                hits[0].redirect.query_sha256 !== digest("?next=" + path)) throw Error("Wrong anonymous next target.");
        }
        return;
    }
    const [account, ...extra] = readJson(opts.accounts).filter(r => r.role === opts.role);
    if (!account || extra.length || typeof account.username !== "string" || typeof account.password !== "string")
        throw Error("Protected account scope mismatch.");
    await action(() => nav("/login/"), "/login/", 200);
    await action(async () => {
        if (!await evaluate(`(() => {
            const f=document.querySelector('form[method=post]');
            if(!f?.elements.username||!f.elements.password||!f.elements.csrfmiddlewaretoken?.value)return false;
            f.elements.username.value=${JSON.stringify(account.username)};
            f.elements.password.value=${JSON.stringify(account.password)};
            setTimeout(()=>f.requestSubmit(),0);return true;
        })()`)) throw Error("Login form unavailable.");
    }, "/login/", 302, "POST", "/identity/");
    const roleLabel = {admin:"业务管理员",student:"学生",teacher:"教师"}[opts.role];
    await verifyPage("authenticated role", `[...document.querySelectorAll('dt')].find(x=>x.textContent.trim()==='业务角色')
        ?.nextElementSibling?.textContent.trim()===${JSON.stringify(roleLabel)}`);
    if (opts.role === "admin") {
        await action(() => adminNav(detail), detail, 200);
        const detailCheck = `(() => {
            const links=[...document.querySelectorAll('main a')];
            const n=[...document.querySelectorAll('main dt')].find(e=>e.textContent.trim()==='设备编号')?.nextElementSibling?.textContent.trim();
            return !!n && links.some(a=>a.pathname===${JSON.stringify(confirm)}&&!a.search) &&
                links.some(a=>a.pathname===${JSON.stringify(history)}&&!a.search) &&
                links.some(a=>a.origin===location.origin&&a.pathname==='/reservations/manage/'&&new URL(a.href).searchParams.get('equipment')===n);
        })()`;
        await verifyPage("device and scoped affected link, not opened", detailCheck);
        await action(() => click(confirm), confirm, 200);
        await verifyPage("status confirmation form and abandon", `(() => {
            const f=document.querySelector('main form[method=post]');
            return !!f?.elements.csrfmiddlewaretoken?.value && new URL(f.action).pathname===${JSON.stringify(confirm)} &&
                [...f.elements.status.options].map(o=>o.value).join(',')===',available,maintenance,disabled' &&
                [...document.querySelectorAll('main a')].some(a=>a.pathname===${JSON.stringify(detail)}&&!a.search);
        })()`);
        await action(() => click(detail), detail, 200);
        await verifyPage("abandon returns to device", detailCheck);
        await action(() => click(history), history, 200);
        for (const id of ids) {
            const h = "/equipment/" + id + "/history/";
            if (h !== history) await action(() => adminNav(h), h, 200);
            const populated = id === sample.populated;
            await verifyPage(populated ? "persisted device history" : "empty device history", populated
                ? "!!document.querySelector('main tbody tr') && [...document.querySelectorAll('main th')].filter(x=>x.textContent.includes('北京时间')).length===2 && !document.querySelector('main form')"
                : "document.querySelector('main').innerText.includes('暂无设备状态变更记录') && !document.querySelector('main table, main form')");
        }
    } else {
        for (const path of [confirm, history]) {
            await action(() => nav(path), path, 403, "GET", path, null);
            await verifyPage("generic role denial", "!document.querySelector('main dl, main table, main form') && !document.body.innerText.includes('暂无设备状态变更记录')");
        }
    }
    await action(() => opts.role === "admin" ? adminNav("/identity/") : nav("/identity/"), "/identity/", 200);
    await signOut();
}
