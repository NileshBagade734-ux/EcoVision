let scene = new THREE.Scene();
let camera = new THREE.PerspectiveCamera(75, window.innerWidth/window.innerHeight, 0.1, 1000);
let renderer = new THREE.WebGLRenderer({ antialias: true });

renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

camera.position.z = 12;

const light = new THREE.DirectionalLight(0xffffff, 1);
light.position.set(5, 10, 7);
scene.add(light);

const categories = ["paper", "plastic", "glass", "metal"];
const colors = {
    paper: 0x3b82f6,
    plastic: 0xf59e0b,
    glass: 0x10b981,
    metal: 0x6b7280
};

let bins = {};
let lids = {};
let wasteCube = null;

categories.forEach((cat, index) => {
    let binGeo = new THREE.BoxGeometry(2, 3, 2);
    let binMat = new THREE.MeshStandardMaterial({ color: colors[cat] });
    let bin = new THREE.Mesh(binGeo, binMat);

    bin.position.x = (index - 1.5) * 4;
    scene.add(bin);
    bins[cat] = bin;

    let lidGeo = new THREE.BoxGeometry(2.2, 0.3, 2.2);
    let lidMat = new THREE.MeshStandardMaterial({ color: 0x222222 });
    let lid = new THREE.Mesh(lidGeo, lidMat);

    lid.position.set(bin.position.x, 2, 0);
    scene.add(lid);
    lids[cat] = lid;
});

function createWaste() {
    if (wasteCube) scene.remove(wasteCube);

    let geo = new THREE.BoxGeometry(1,1,1);
    let mat = new THREE.MeshStandardMaterial({ color: 0xffffff });
    wasteCube = new THREE.Mesh(geo, mat);

    wasteCube.position.set(0, 6, 0);
    scene.add(wasteCube);
}

function routeWaste(label) {
    if (!bins[label]) return;

    createWaste();

    let targetX = bins[label].position.x;

    function animateDrop() {
        if (wasteCube.position.y > 0) {
            wasteCube.position.y -= 0.1;
            wasteCube.position.x += (targetX - wasteCube.position.x) * 0.1;
            requestAnimationFrame(animateDrop);
        }
    }

    lids[label].rotation.x = -0.7;

    animateDrop();

    setTimeout(() => {
        lids[label].rotation.x = 0;
    }, 2000);
}

function animate() {
    requestAnimationFrame(animate);
    renderer.render(scene, camera);
}
animate();

setInterval(() => {
    fetch('../shared/label.json')
        .then(response => response.json())
        .then(data => {
            routeWaste(data.label);
        })
        .catch(() => {});
}, 2000);