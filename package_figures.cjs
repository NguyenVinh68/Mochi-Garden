const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const root = __dirname;
const outputRoot = path.resolve(root, "../../outputs/MochiGardenFigures");
const productRows = JSON.parse(fs.readFileSync(path.join(root, "figure_products.json"), "utf8"));
const factorySource = fs.readFileSync(path.join(root, "figure_factory.js"), "utf8");
const sandbox = {};
vm.createContext(sandbox);
vm.runInContext(factorySource + "\nglobalThis.createFigure = figureSvg;", sandbox);

const productsDir = path.join(outputRoot, "products");
fs.mkdirSync(productsDir, { recursive: true });
const sourceProductsDir = path.join(root, "static", "products");
for (const product of productRows) {
  const svg = sandbox.createFigure(product);
  if (!svg.startsWith("<svg ") || !svg.includes("<title>")) {
    throw new Error("Invalid SVG generated for " + product.id);
  }
  fs.writeFileSync(path.join(productsDir, product.id + ".svg"), svg, "utf8");
  fs.writeFileSync(path.join(sourceProductsDir, product.id + ".svg"), svg, "utf8");
}
fs.writeFileSync(path.join(outputRoot, "catalog.json"), JSON.stringify(productRows, null, 2), "utf8");
fs.writeFileSync(
  path.join(outputRoot, "README.txt"),
  "Mochi Garden — Bộ sưu tập 200 figure\n\n" +
    "200 mẫu SVG vector, lấy cảm hứng từ ảnh figure bạn gửi: đầu lớn, mắt bóng, má hồng, nụ cười, tay giơ cầm phụ kiện, áo len đan và đế trưng bày. " +
    "Mỗi mẫu giữ loài, tên, trang phục và độ hiếm theo catalog.\n\n" +
    "products/garden-001.svg đến garden-200.svg: ảnh riêng, có thể mở và chỉnh sửa trong Figma.\n" +
    "catalog.json: danh sách tên, loài, trang phục và độ hiếm của 200 sản phẩm.\n\n" +
    "Ảnh sản phẩm trong ứng dụng cũng đã được cập nhật theo cùng bộ hình.\n",
  "utf8",
);
console.log(JSON.stringify({ count: productRows.length, outputRoot, first: productRows[0].id, last: productRows.at(-1).id }));
