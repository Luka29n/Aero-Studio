FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl python3-numpy python3-paraview \
 && curl -fsSL https://dl.openfoam.org/gpg.key -o /etc/apt/keyrings/openfoam.asc \
 && echo "deb [signed-by=/etc/apt/keyrings/openfoam.asc] http://dl.openfoam.org/ubuntu noble main" > /etc/apt/sources.list.d/openfoam.list \
 && apt-get update && apt-get install -y --no-install-recommends openfoam14 \
 && useradd --create-home aero && mkdir /home/aero/AeroCFD && chown aero:aero /home/aero/AeroCFD \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY index.html model.py solver.py service.py ./
USER aero
ENV HOME=/home/aero AERO_BIND=0.0.0.0
RUN bash -c 'source /opt/openfoam14/etc/bashrc && command -v foamRun && test -d "$FOAM_TUTORIALS/incompressibleFluid/motorBikeSteady" && python3 -B -c "import service"'
CMD ["bash","-c","source /opt/openfoam14/etc/bashrc && exec python3 -Bu service.py"]

