import { $, docker, job } from "jsr:@pandaci/workflow";

job("imagen", () => {
  docker("manupa16/paddlesurftime", () => {
    $`uv run task test`;
  });
});

for (const python of ["3.14", "3.16"]) {
  job(`versiones ${python}`, () => {
    docker("buildpack-deps:curl", () => {
      $`curl -LsSf https://astral.sh/uv/install.sh | sh && ~/.local/bin/uv run --python ${python} task test`;
    });
  });
}
