# -*- mode: ruby -*-
# vi: set ft=ruby :
Vagrant.configure("2") do |config|
  # Base box
  config.vm.box = "debian/bookworm64"

  # Forward port 8090 in VM to 8090 on host (for Jenkins)
  config.vm.network "forwarded_port", guest: 8090, host: 8090

  # Give VM 2GB of RAM
  config.vm.provider "virtualbox" do |vb|
    vb.memory = "2046"
  end

  # Give VM 20GB disk
  config.vm.disk :disk, size: "20GB", primary: true

  # Provision VM
  config.vm.provision "shell", inline: <<-SHELL
    # Update system
    apt update
    apt upgrade -y

    # Install Java for Jenkins
    apt install -y openjdk-11-jdk wget gnupg2 lsb-release sudo

    # Install Jenkins
    wget -q -O - https://pkg.jenkins.io/debian/jenkins.io.key | apt-key add -
    sh -c 'echo deb https://pkg.jenkins.io/debian binary/ > /etc/apt/sources.list.d/jenkins.list'
    apt update
    apt install -y jenkins
    systemctl enable jenkins
    systemctl start jenkins

    # Give Jenkins passwordless sudo
    echo "jenkins ALL=(ALL) NOPASSWD: ALL" >> /etc/sudoers

    # Install Docker
    apt install -y docker.io python-is-python3
    groupadd docker || true
    usermod -aG docker vagrant

    # Install Minikube
    wget https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
    install minikube-linux-amd64 /usr/local/bin/minikube

    # Install kubectl
    wget "https://dl.k8s.io/release/v1.28.3/bin/linux/amd64/kubectl"
    install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
  SHELL
end
